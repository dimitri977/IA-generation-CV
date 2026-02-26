"""
Views for CV Generation AI Application
"""
import json
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import JsonResponse, FileResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET
from django.contrib import messages
from django.core.files.base import ContentFile

from .models import Conversation, Message, CVData
from .forms import CustomUserCreationForm, CVStyleForm
from .services.llm_service import LLMService
from .services.translation_service import TranslationService
from .services.speech_service import SpeechService
from .services.pdf_service import PDFService


def home(request):
    """Home page view"""
    return render(request, 'cv_app/home.html')


def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès!')
            return redirect('chat')
    else:
        form = CustomUserCreationForm()
    return render(request, 'cv_app/register.html', {'form': form})


@login_required
def chat_view(request, conversation_id=None):
    """Main chat interface view"""
    conversations = Conversation.objects.filter(user=request.user)

    if conversation_id:
        conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    else:
        # Get or create active conversation
        conversation = conversations.filter(is_completed=False).first()
        if not conversation:
            conversation = Conversation.objects.create(
                user=request.user,
                title="Nouveau CV"
            )
            # Add system message
            Message.objects.create(
                conversation=conversation,
                role='system',
                content=get_system_prompt()
            )
            # Add welcome message
            Message.objects.create(
                conversation=conversation,
                role='assistant',
                content=get_welcome_message()
            )

    chat_messages = conversation.messages.exclude(role='system')
    style_form = CVStyleForm()

    context = {
        'conversation': conversation,
        'conversations': conversations,
        'messages': chat_messages,
        'style_form': style_form,
    }
    return render(request, 'cv_app/chat.html', context)


@login_required
def new_conversation(request):
    """Create a new conversation"""
    conversation = Conversation.objects.create(
        user=request.user,
        title="Nouveau CV"
    )
    Message.objects.create(
        conversation=conversation,
        role='system',
        content=get_system_prompt()
    )
    Message.objects.create(
        conversation=conversation,
        role='assistant',
        content=get_welcome_message()
    )
    return redirect('chat_detail', conversation_id=conversation.id)


@login_required
@require_POST
def send_message(request):
    """API endpoint to send a message and get AI response"""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        conversation_id = data.get('conversation_id')
        is_voice = data.get('is_voice', False)

        if not user_message:
            return JsonResponse({'error': 'Message vide'}, status=400)

        conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)

        # Detect and translate if needed
        translation_service = TranslationService()
        detected_lang = translation_service.detect_language(user_message)

        original_message = user_message
        if detected_lang and detected_lang != 'fr':
            user_message = translation_service.translate(user_message, target='fr')

        # Save user message
        Message.objects.create(
            conversation=conversation,
            role='user',
            content=original_message,
            is_voice_input=is_voice,
            original_language=detected_lang
        )

        history = list(conversation.messages.all().values('role', 'content'))
        messages_list = [{'role': m['role'], 'content': m['content']} for m in history]
        messages_list.append({'role': 'user', 'content': user_message})

        # Get AI response
        llm_service = LLMService()
        ai_response = llm_service.chat(messages_list)

        # Update CV data if information extracted
        cv_data = update_cv_data(conversation, user_message, ai_response)

        if cv_data and cv_data.get_completion_percentage() > 10:
            generate_unique_cv_template(cv_data)

        # Save AI response
        Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=ai_response
        )

        # Update conversation
        conversation.save()

        return JsonResponse({
            'response': ai_response,
            'detected_language': detected_lang,
            'translated': detected_lang and detected_lang != 'fr',
            'cv_preview': cv_data.to_dict() if cv_data else None,
            'completion_percentage': cv_data.get_completion_percentage() if cv_data else 0
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def speech_to_text(request):
    """API endpoint for speech-to-text conversion"""
    try:
        audio_file = request.FILES.get('audio')
        if not audio_file:
            return JsonResponse({'error': 'Aucun fichier audio'}, status=400)

        speech_service = SpeechService()
        text = speech_service.transcribe(audio_file)

        return JsonResponse({'text': text})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def translate_text(request):
    """API endpoint for text translation"""
    try:
        data = json.loads(request.body)
        text = data.get('text', '')
        target_lang = data.get('target', 'fr')

        translation_service = TranslationService()
        translated = translation_service.translate(text, target=target_lang)

        return JsonResponse({'translated': translated})

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
def generate_cv(request):
    """API endpoint to generate PDF CV"""
    try:
        body_unicode = request.body.decode('utf-8')
        print(f"[v0] generate_cv: {body_unicode}")

        try:
            data = json.loads(body_unicode)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON invalide'}, status=400)

        conversation_id = data.get('conversation_id')
        style = data.get('style', 'moderne')
        language = data.get('language', 'fr')

        if not conversation_id:
            return JsonResponse({'error': 'conversation_id manquant'}, status=400)

        conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)

        cv_data = CVData.objects.filter(conversation=conversation).first()
        if not cv_data:
            cv_data = CVData.objects.create(conversation=conversation)

        if not cv_data.nom or not cv_data.prenom or not cv_data.email:
            print(f"[v0] Erreur: Nom ou prénom ou email manquant")
            return JsonResponse({
                'error': 'Informations complètes manquantes. Veuillez fournir au minimum: nom, prénom, email.',
                'details': {
                    'nom': bool(cv_data.nom),
                    'prenom': bool(cv_data.prenom),
                    'email': bool(cv_data.email)
                }
            }, status=400)

        if not cv_data.titre_professionnel:
            return JsonResponse({
                'error': 'Veuillez fournir un titre ou poste professionnel minimum',
            }, status=400)

        if style == 'random':
            import random
            style = random.choice(['moderne', 'corporate', 'etudiant', 'academique', 'creatif'])

        cv_data.style = style
        cv_data.langue_cv = language
        cv_data.model_selected = True
        cv_data.save()

        # Translate CV if needed
        if language != 'fr':
            translation_service = TranslationService()
            cv_dict = cv_data.to_dict()
            translated_dict = translate_cv_data(cv_dict, language, translation_service)
            for key, value in translated_dict.items():
                if hasattr(cv_data, key):
                    setattr(cv_data, key, value)

        pdf_service = PDFService()
        try:
            pdf_content = pdf_service.generate(cv_data)
        except Exception as e:
            print(f"[v0] PDF generation error: {e}")
            return JsonResponse({'error': f'Erreur lors de la génération du PDF: {str(e)}'}, status=500)

        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"cv_{cv_data.prenom}_{cv_data.nom}_{style}_{timestamp}.pdf"
        cv_data.pdf_file.save(filename, ContentFile(pdf_content))
        cv_data.save()

        # Mark conversation as completed
        conversation.is_completed = True
        conversation.title = f"CV - {cv_data.prenom} {cv_data.nom}"
        conversation.save()

        return JsonResponse({
            'success': True,
            'cv_id': cv_data.id,
            'style': style,
            'download_url': f'/api/download-cv/{cv_data.id}/'
        })

    except Exception as e:
        print(f"[v0] Exception: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_GET
def download_cv(request, cv_id):
    """Download generated CV PDF"""
    cv_data = get_object_or_404(CVData, id=cv_id, conversation__user=request.user)

    if not cv_data.pdf_file:
        raise Http404("CV non trouvé")

    return FileResponse(
        cv_data.pdf_file.open('rb'),
        as_attachment=True,
        filename=f"CV_{cv_data.prenom}_{cv_data.nom}.pdf"
    )


@login_required
@require_GET
def get_cv_preview(request, conversation_id):
    """API endpoint to get real-time CV preview"""
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)

    try:
        cv_data = conversation.cv_data
        return JsonResponse({
            'cv_data': cv_data.to_dict(),
            'completion_percentage': cv_data.get_completion_percentage()
        })
    except CVData.DoesNotExist:
        return JsonResponse({
            'cv_data': None,
            'completion_percentage': 0
        })


@login_required
@require_POST
def update_cv_style(request, cv_id):
    """API endpoint to update CV style"""
    try:
        data = json.loads(request.body)
        new_style = data.get('style')

        cv_data = get_object_or_404(CVData, id=cv_id, conversation__user=request.user)
        cv_data.style = new_style
        cv_data.save()

        # Regenerate PDF with new style
        pdf_service = PDFService()
        pdf_content = pdf_service.generate(cv_data)

        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"cv_{cv_data.prenom}_{cv_data.nom}_{new_style}_{timestamp}.pdf"
        cv_data.pdf_file.save(filename, ContentFile(pdf_content))
        cv_data.save()

        return JsonResponse({
            'success': True,
            'message': 'Style mis à jour avec succès',
            'download_url': f'/api/download-cv/{cv_data.id}/'
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def history_view(request):
    """View conversation and CV history"""
    conversations = Conversation.objects.filter(
        user=request.user,
        cv_data__isnull=False
    ).prefetch_related('cv_data').order_by('-updated_at')

    return render(request, 'cv_app/history.html', {'conversations': conversations})


@login_required
def cv_preview(request, cv_id):
    """Preview CV data"""
    cv_data = get_object_or_404(CVData, id=cv_id, conversation__user=request.user)
    return render(request, 'cv_app/cv_preview.html', {'cv_data': cv_data})


@login_required
@require_POST
def delete_cv(request, cv_id):
    """Delete a CV"""
    cv_data = get_object_or_404(CVData, id=cv_id, conversation__user=request.user)
    cv_data.delete()
    messages.success(request, 'CV supprimé avec succès.')
    return redirect('history')


@login_required
@require_POST
def delete_conversation(request, conversation_id):
    """Delete a conversation"""
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    conversation.delete()
    messages.success(request, 'Conversation supprimée avec succès.')
    return redirect('history')


@login_required
@require_POST
def update_cv_html(request, cv_id):
    """API endpoint to update CV HTML content (interactive editor)"""
    try:
        data = json.loads(request.body)
        new_html = data.get('html_content')

        if not new_html:
            return JsonResponse({'error': 'Contenu HTML vide'}, status=400)

        cv_data = get_object_or_404(CVData, id=cv_id, conversation__user=request.user)
        cv_data.html_content = new_html
        cv_data.save()

        return JsonResponse({'success': True, 'message': 'CV mis à jour avec succès'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# Helper Functions

def get_system_prompt():
    """Get the system prompt for the CV generation AI"""
    return """Tu es un assistant IA spécialisé dans la création de CV professionnels. 
Tu dois collecter les informations suivantes de manière conversationnelle et naturelle:

1. Identité (nom, prénom)
2. Date de naissance
3. Coordonnées (email, téléphone, adresse)
4. Titre professionnel souhaité
5. Objectif professionnel
6. Expériences professionnelles (poste, entreprise, dates, responsabilités)
7. Formations (diplôme, établissement, année)
8. Compétences techniques et soft skills
9. Langues parlées et niveaux
10. Centres d'intérêt
11. Références (optionnel)

Instructions:
- Pose une ou deux questions à la fois maximum
- Reformule les réponses si nécessaire pour les rendre plus professionnelles
- Détecte les informations manquantes et pose des questions complémentaires
- Sois encourageant et professionnel
- Quand tu as suffisamment d'informations, propose de générer le CV
- Réponds toujours en français sauf si l'utilisateur parle une autre langue"""


def get_welcome_message():
    """Get the welcome message for new conversations"""
    return """Bonjour! 👋 Je suis votre assistant pour la création de CV professionnels.

Je vais vous guider étape par étape pour créer un CV adapté à votre profil et vos objectifs.

Pour commencer, pourriez-vous me donner votre **nom complet** et le **poste ou domaine** dans lequel vous souhaitez travailler?

💡 Vous pouvez aussi utiliser le microphone pour me parler!"""


def update_cv_data(conversation, user_message, ai_response):
    """Extract and update CV data from conversation using pattern matching"""
    import json
    import re

    cv_data, created = CVData.objects.get_or_create(conversation=conversation)

    combined_content = f"{user_message} {ai_response}".lower()

    # Pattern-based extraction for robust data collection
    # Name extraction
    if not cv_data.nom or not cv_data.prenom:
        # Pattern: "Je m'appelle PRENOM NOM" or "Je suis PRENOM NOM"
        name_patterns = [
            r"m'appelle\s+([A-Z][a-zàâäæçéèêëìîïñòôöœùûüýÿ\-]+)\s+([A-Z][a-zàâäæçéèêëìîïñòôöœùûüýÿ\-]+)",
            r"suis\s+([A-Z][a-zàâäæçéèêëìîïñòôöœùûüýÿ\-]+)\s+([A-Z][a-zàâäæçéèêëìîïñòôöœùûüýÿ\-]+)",
            r"appel(?:le|é)\s+([A-Z][a-zàâäæçéèêëìîïñòôöœùûüýÿ\-]+)\s+([A-Z][a-zàâäæçéèêëìîïñòôöœùûüýÿ\-]+)",
        ]
        for pattern in name_patterns:
            match = re.search(pattern, combined_content, re.IGNORECASE)
            if match:
                cv_data.prenom = match.group(1).capitalize()
                cv_data.nom = match.group(2).capitalize()
                break

    # Email extraction
    if not cv_data.email:
        email_pattern = r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        email_match = re.search(email_pattern, combined_content)
        if email_match:
            cv_data.email = email_match.group(1)

    # Phone extraction
    if not cv_data.telephone:
        phone_patterns = [
            r'(?:\+33|0)\s?[1-9](?:\s?\d{2}){4}',
            r'0\d{9}',
            r'\+33\d{9}',
            r'\d{2}\s?\d{2}\s?\d{2}\s?\d{2}\s?\d{2}',
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, user_message)
            if phone_match:
                cv_data.telephone = phone_match.group(0)
                break

    # Professional title extraction
    if not cv_data.titre_professionnel:
        title_keywords = [
            'développeur', 'ingénieur', 'designer', 'manager', 'consultant',
            'analyste', 'architecte', 'assistant', 'responsable', 'coordinateur',
            'chercheur', 'professeur', 'formateur', 'commercial', 'directeur'
        ]
        for keyword in title_keywords:
            if keyword in combined_content:
                # Extract the full title phrase
                title_pattern = rf'(?:un|une|en tant que|poste de|titre de|postuler pour)\s+(?:un|une)?\s*([a-z\s]+{keyword}[a-z\s]*)'
                title_match = re.search(title_pattern, combined_content, re.IGNORECASE)
                if title_match:
                    cv_data.titre_professionnel = title_match.group(1).strip().capitalize()
                    break
                else:
                    cv_data.titre_professionnel = f"{keyword.capitalize()}"
                    break

    # Objective extraction
    if not cv_data.objectif:
        objective_patterns = [
            r"objectif\s*(?:professionnel|est|:)\s*([^.!?]{20,150})",
            r"cherche\s+(?:un|une|à)\s+([^.!?]{20,150})",
            r"souhaite\s+([^.!?]{20,150})",
        ]
        for pattern in objective_patterns:
            obj_match = re.search(pattern, combined_content, re.IGNORECASE)
            if obj_match:
                cv_data.objectif = obj_match.group(1).strip()
                break

    # Save extracted data
    cv_data.save()
    print(f"[v0] CV Data extracted: nom={cv_data.nom}, prenom={cv_data.prenom}, email={cv_data.email}, titre={cv_data.titre_professionnel}")

    return cv_data


def translate_cv_data(cv_dict, target_lang, translation_service):
    """Translate CV data to target language"""
    translated = {}
    text_fields = ['objectif', 'titre_professionnel', 'adresse']

    for key, value in cv_dict.items():
        if key in text_fields and value:
            translated[key] = translation_service.translate(value, target=target_lang)
        elif isinstance(value, list):
            translated[key] = []
            for item in value:
                if isinstance(item, dict):
                    translated_item = {}
                    for k, v in item.items():
                        if isinstance(v, str):
                            translated_item[k] = translation_service.translate(v, target=target_lang)
                        else:
                            translated_item[k] = v
                    translated[key].append(translated_item)
                elif isinstance(item, str):
                    translated[key].append(translation_service.translate(item, target=target_lang))
                else:
                    translated[key].append(item)
        else:
            translated[key] = value

    return translated


def generate_unique_cv_template(cv_data):
    """Generate a unique HTML/CSS template using Groq"""
    llm_service = LLMService()
    cv_dict = cv_data.to_dict()

    prompt = f"""Crée un design de CV HTML/CSS unique et complet pour: {json.dumps(cv_dict)}.
    
    Règles:
    1. Code HTML complet avec <style> interne.
    2. Design moderne avec une structure claire.
    3. Ajoute contenteditable="true" sur tous les textes pour permettre l'édition.
    4. Retourne UNIQUEMENT le code brut, sans balises markdown \`\`\`html."""

    try:
        html_code = llm_service.chat([
            {'role': 'system', 'content': 'Tu es un designer web. Tu ne génères que du code HTML/CSS pur sans texte explicatif.'},
            {'role': 'user', 'content': prompt}
        ])

        final_html = html_code.strip()
        if "\`\`\`html" in final_html:
            final_html = final_html.split("\`\`\`html")[1].split("\`\`\`")[0]
        elif "\`\`\`" in final_html:
            final_html = final_html.split("\`\`\`")[1].split("\`\`\`")[0]

        cv_data.html_content = final_html.strip()
        cv_data.save()
    except Exception as e:
        print(f"[v0] Erreur template: {e}")


@login_required
def select_cv_model(request, conversation_id):
    """Page to select CV model before generation"""
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)

    try:
        cv_data = conversation.cv_data
    except CVData.DoesNotExist:
        return JsonResponse({'error': 'Pas de données CV trouvées'}, status=404)

    # Vérifier que les infos minimales sont présentes
    if not cv_data.nom or not cv_data.prenom or not cv_data.email:
        return JsonResponse({
            'error': 'Informations insuffisantes pour générer un CV',
            'missing': {
                'nom': not bool(cv_data.nom),
                'prenom': not bool(cv_data.prenom),
                'email': not bool(cv_data.email),
            }
        }, status=400)

    models = [
        {
            'name': 'Moderne',
            'value': 'moderne',
            'description': 'Design minimaliste et contemporary',
            'icon': '✨'
        },
        {
            'name': 'Corporate',
            'value': 'corporate',
            'description': 'Professionnel et structuré',
            'icon': '💼'
        },
        {
            'name': 'Étudiant',
            'value': 'etudiant',
            'description': 'Léger et coloré',
            'icon': '🎓'
        },
        {
            'name': 'Académique',
            'value': 'academique',
            'description': 'Formel et classique',
            'icon': '📚'
        },
        {
            'name': 'Créatif',
            'value': 'creatif',
            'description': 'Original et unique',
            'icon': '🎨'
        }
    ]

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'models': models,
            'cv_data': {
                'nom': cv_data.nom,
                'prenom': cv_data.prenom,
                'titre_professionnel': cv_data.titre_professionnel,
            }
        })

    context = {
        'conversation': conversation,
        'cv_data': cv_data,
        'models': models,
    }
    return render(request, 'cv_app/select_model.html', context)
