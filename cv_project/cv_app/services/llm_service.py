"""
LLM Service for AI chat functionality using Groq API
"""
import os
from django.conf import settings

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False


class LLMService:
    """Service for interacting with LLM APIs via Groq"""

    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL_CHAT

        if GROQ_AVAILABLE and self.api_key:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None

    def chat(self, messages, model=None, temperature=0.7):
        """
        Send messages to LLM and get response via Groq

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model to use (default: from settings)
            temperature: Response creativity (0-1)

        Returns:
            str: AI response text
        """
        if not self.client:
            return self._fallback_response(messages)

        model = model or self.model

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=1500
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Groq LLM Error: {e}")
            return self._fallback_response(messages)

    def extract_json(self, text):
        """
        Extract JSON from text with markdown code blocks

        Args:
            text: Text potentially containing JSON

        Returns:
            dict: Parsed JSON data or empty dict
        """
        import json
        import re

        # Try different JSON extraction methods
        # Method 1: Look for \`\`\`json blocks
        if "\`\`\`json" in text:
            try:
                json_str = text.split("\`\`\`json")[1].split("\`\`\`")[0]
                return json.loads(json_str.strip())
            except:
                pass

        # Method 2: Look for generic code blocks
        if "\`\`\`" in text:
            try:
                json_str = text.split("\`\`\`")[1].split("\`\`\`")[0]
                return json.loads(json_str.strip())
            except:
                pass

        # Method 3: Try to parse the whole text
        try:
            return json.loads(text.strip())
        except:
            pass

        # Method 4: Look for JSON object pattern
        json_match = re.search(r'\{[^{}]*\}', text)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass

        return {}

    def _fallback_response(self, messages):
        """Fallback response when API is not available"""
        last_message = messages[-1]['content'].lower() if messages else ""

        # Simple rule-based responses for demo
        if any(word in last_message for word in ['bonjour', 'salut', 'hello']):
            return "Bonjour! Je suis votre assistant CV. Commençons par votre nom complet et le poste que vous visez."

        if any(word in last_message for word in ['nom', 'appelle']):
            return "Parfait! Maintenant, pourriez-vous me donner votre adresse email et votre numéro de téléphone?"

        if '@' in last_message or 'email' in last_message:
            return "Très bien! Parlez-moi de votre dernière expérience professionnelle: quel poste, quelle entreprise et pendant combien de temps?"

        if any(word in last_message for word in ['experience', 'travail', 'poste', 'entreprise']):
            return "Excellent! Quelles sont vos principales compétences techniques et qualités personnelles?"

        if any(word in last_message for word in ['competence', 'skill', 'qualite']):
            return "Super! Quelle est votre formation? (Diplôme, établissement, année d'obtention)"

        if any(word in last_message for word in ['diplome', 'formation', 'etude', 'ecole', 'universite']):
            return "Parfait! Quelles langues parlez-vous et à quel niveau? (Courant, intermédiaire, notions)"

        if any(word in last_message for word in ['langue', 'francais', 'anglais', 'english']):
            return "Très bien! Avez-vous des centres d'intérêt ou hobbies à mentionner? Sinon, tapez 'non'."

        if any(word in last_message for word in ['interet', 'hobby', 'loisir', 'sport', 'non']):
            return "Excellent! J'ai collecté suffisamment d'informations. Voulez-vous que je génère votre CV maintenant? Vous pouvez choisir un style: moderne, corporate, étudiant, académique ou créatif."

        if any(word in last_message for word in ['genere', 'cv', 'moderne', 'corporate', 'etudiant', 'oui']):
            return "Parfait! Cliquez sur le bouton 'Générer CV' ci-dessous pour télécharger votre CV au format PDF."

        return "Continuons. Pouvez-vous me donner plus de détails sur votre parcours professionnel ou vos compétences?"


class MockLLMService(LLMService):
    """Mock LLM Service for testing"""

    def __init__(self):
        self.client = None
        self.model = "llama-3.3-70b-versatile"

    def chat(self, messages, model=None, temperature=None):
        return self._fallback_response(messages)
