# CV Generation AI - Application Django avec Groq

Application intelligente de génération de CV utilisant l'IA Groq pour le chat conversationnel et la transcription vocale.

## ✨ Fonctionnalités

- Chat conversationnel IA pour collecter les informations du CV
- Entrée vocale avec transcription automatique (Groq Whisper)
- Traduction multi-langues (français, anglais, espagnol + langues camerounaises)
- Génération de CV PDF avec 5 styles professionnels
- Historique des conversations et CV sauvegardés
- Interface utilisateur responsive
- Panel d'administration Django

## 🚀 Installation

### 1. Prérequis
- Python 3.10+
- pip
- virtualenv (recommandé)
- Compte Groq (gratuit) - https://console.groq.com

### 2. Installation

\`\`\`bash
# Cloner ou extraire le projet
cd cv-generation-ai

# Créer un environnement virtuel
python -m venv env

# Activer l'environnement
# Windows:
env\Scripts\activate
# Linux/Mac:
source env/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
# Copiez .env.example vers .env
cp .env.example .env
# Éditer .env avec votre clé API Groq

# Migrations de la base de données
python manage.py makemigrations
python manage.py migrate

# Créer un superutilisateur pour l'admin
python manage.py createsuperuser

# Lancer le serveur de développement
python manage.py runserver
\`\`\`

### 3. Accès
- Application principale: http://127.0.0.1:8000/
- Panel admin Django: http://127.0.0.1:8000/admin/

## 🔑 Configuration des Clés API

### Obtenir votre clé Groq (GRATUIT)

1. Créez un compte sur https://console.groq.com
2. Allez dans "API Keys" 
3. Créez une nouvelle clé API
4. Copiez la clé qui commence par `gsk_`

### Configurer le fichier `.env`

Éditez le fichier `.env` et remplacez les valeurs :

\`\`\`env
# Clé Groq (OBLIGATOIRE)
GROQ_API_KEY=gsk_votre_cle_groq_ici

# Modèles Groq recommandés
GROQ_MODEL_LLM=llama-3.3-70b-versatile
GROQ_MODEL_TRANSLATION=whisper-large-v3-turbo

# Variables de compatibilité
API_KEY_LLM=gsk_votre_cle_groq_ici
API_KEY_SPEECH_TO_TEXT=gsk_votre_cle_groq_ici

# Clé de traduction (OPTIONNEL - pour DeepL)
# API_KEY_TRANSLATION=votre_cle_deepl

# Django
SECRET_KEY=votre_secret_django_unique
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
\`\`\`

## 📋 Modèles Groq Disponibles

### Pour le Chat (LLM)
- `llama-3.3-70b-versatile` (recommandé - rapide et puissant)
- `llama-3.1-70b-versatile`
- `mixtral-8x7b-32768`

### Pour la Transcription Vocale
- `whisper-large-v3-turbo` (recommandé - très rapide)
- `whisper-large-v3`

## 📁 Structure du Projet

\`\`\`
cv-generation-ai/
├── manage.py                    # Script principal Django
├── requirements.txt             # Dépendances Python
├── .env.example                # Template de configuration
├── .env                        # Configuration (à créer)
├── cv_project/                 # Configuration Django
│   ├── settings.py            # Paramètres du projet
│   ├── urls.py                # Routes principales
│   └── wsgi.py                # Configuration WSGI
├── cv_app/                     # Application principale
│   ├── models.py              # Modèles de données
│   ├── views.py               # Vues et logique
│   ├── urls.py                # Routes de l'app
│   ├── forms.py               # Formulaires
│   ├── admin.py               # Configuration admin
│   ├── services/              # Services métier
│   │   ├── llm_service.py     # Chat IA (Groq)
│   │   ├── translation_service.py  # Traduction
│   │   ├── speech_service.py  # Transcription (Groq Whisper)
│   │   └── pdf_service.py     # Génération PDF
│   ├── templates/             # Templates HTML
│   │   └── cv_app/
│   │       ├── base.html
│   │       ├── home.html
│   │       ├── chat.html
│   │       ├── history.html
│   │       └── cv_preview.html
│   └── static/                # Fichiers statiques
│       └── cv_app/
│           ├── css/
│           │   └── style.css
│           └── js/
│               └── chat.js
├── media/                      # Fichiers uploadés
│   └── cvs/                   # CV générés
└── db.sqlite3                 # Base de données SQLite
\`\`\`

## 🎨 Styles de CV Disponibles

1. **Moderne** - Design épuré avec sections colorées
2. **Corporate** - Style professionnel formel
3. **Étudiant** - Adapté aux jeunes diplômés
4. **Académique** - Pour postes de recherche/enseignement
5. **Créatif** - Design original avec mise en page dynamique

## 🌍 Langues Supportées

### Interface et Chat
- Français (par défaut)
- Anglais
- Espagnol
- Langues camerounaises (ewondo, duala, bassa, fulfulde)

### Traduction Automatique
- Détection automatique de la langue d'entrée
- Traduction des CV générés dans la langue cible
- Fallback vers Google Translate si DeepL non configuré

## 🔧 Dépannage

### Erreur "No module named 'django'"
\`\`\`bash
# Vérifiez que l'environnement virtuel est activé
# Vous devez voir (env) au début de la ligne

# Réinstallez les dépendances
pip install -r requirements.txt
\`\`\`

### Erreur "No module named 'groq'"
\`\`\`bash
pip install groq
\`\`\`

### L'IA ne répond pas correctement
- Vérifiez que votre clé Groq est valide dans `.env`
- Vérifiez que `GROQ_API_KEY` est bien définie
- Testez votre clé sur https://console.groq.com/playground

### La transcription vocale ne fonctionne pas
- Vérifiez que le microphone est autorisé dans le navigateur
- Vérifiez que `GROQ_MODEL_TRANSLATION=whisper-large-v3-turbo`
- Essayez avec un fichier audio au format WAV ou MP3

### Erreur de base de données
\`\`\`bash
# Supprimez la base de données et recréez-la
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
\`\`\`

## 📚 Documentation des Services

### LLMService (Chat IA)
Utilise l'API Groq pour générer des réponses conversationnelles intelligentes.
- Modèle par défaut: `llama-3.3-70b-versatile`
- Fallback: Réponses basiques si API indisponible

### SpeechService (Transcription)
Convertit l'audio en texte avec Groq Whisper.
- Modèle: `whisper-large-v3-turbo`
- Fallback: Google Speech Recognition

### PDFService (Génération CV)
Crée des PDF professionnels avec ReportLab.
- 5 styles personnalisables
- Format A4 standard
- Export en bytes pour téléchargement

### TranslationService (Traduction)
Traduit les textes entre plusieurs langues.
- Support DeepL (premium)
- Fallback: Google Translate (gratuit)

## 🤝 Contribution

Ce projet est open source. Les contributions sont les bienvenues!

## 📄 Licence

MIT License

## 💬 Support

Pour toute question ou problème:
1. Vérifiez la section Dépannage ci-dessus
2. Consultez la documentation Groq: https://console.groq.com/docs
3. Ouvrez une issue sur le dépôt GitHub

---

**Développé avec ❤️ en utilisant Django et l'API Groq**
