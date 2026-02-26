"""
Models for CV Generation AI Application
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json


class Conversation(models.Model):
    """Model to store chat conversations"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    title = models.CharField(max_length=255, default="Nouvelle conversation")
    language = models.CharField(max_length=50, default='fr')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-updated_at']
        verbose_name = "Conversation"
        verbose_name_plural = "Conversations"

    def __str__(self):
        return f"{self.user.username} - {self.title} ({self.created_at.strftime('%d/%m/%Y')})"


class Message(models.Model):
    """Model to store individual messages"""
    ROLE_CHOICES = [
        ('user', 'Utilisateur'),
        ('assistant', 'Assistant'),
        ('system', 'Système'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_voice_input = models.BooleanField(default=False)
    original_language = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        ordering = ['created_at']
        verbose_name = "Message"
        verbose_name_plural = "Messages"

    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


class CVData(models.Model):
    """Model to store CV data"""
    STYLE_CHOICES = [
        ('moderne', 'Moderne'),
        ('corporate', 'Corporate'),
        ('etudiant', 'Étudiant'),
        ('academique', 'Académique'),
        ('creatif', 'Créatif'),
    ]

    conversation = models.OneToOneField(Conversation, on_delete=models.CASCADE, related_name='cv_data')

    # Personal Information
    nom = models.CharField(max_length=100, blank=True)
    prenom = models.CharField(max_length=100, blank=True)
    date_naissance = models.DateField(null=True, blank=True)
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=50, blank=True)
    adresse = models.TextField(blank=True)
    photo = models.ImageField(upload_to='cv_photos/', blank=True, null=True)

    # Professional Information
    titre_professionnel = models.CharField(max_length=200, blank=True)
    objectif = models.TextField(blank=True)
    experiences = models.JSONField(default=list, blank=True)  # Liste d'expériences
    formations = models.JSONField(default=list, blank=True)   # Liste de formations
    competences = models.JSONField(default=list, blank=True)  # Liste de compétences
    langues = models.JSONField(default=list, blank=True)      # Liste de langues
    centres_interet = models.JSONField(default=list, blank=True)
    references = models.JSONField(default=list, blank=True)

    # CV Settings
    style = models.CharField(max_length=50, choices=STYLE_CHOICES, default='moderne')
    langue_cv = models.CharField(max_length=50, default='fr')

    model_selected = models.BooleanField(default=False)

    # Generated Files
    pdf_file = models.FileField(upload_to='cvs/pdf/', blank=True, null=True)

    html_content = models.TextField(blank=True, help_text="Contenu HTML/CSS éditable du CV")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Données CV"
        verbose_name_plural = "Données CV"

    def __str__(self):
        return f"CV de {self.prenom} {self.nom}"

    def get_completion_percentage(self):
        """Calculate CV completion percentage"""
        fields = [
            self.nom, self.prenom, self.email, self.telephone,
            self.titre_professionnel, self.objectif
        ]
        json_fields = [
            self.experiences, self.formations, self.competences, self.langues
        ]

        completed = sum(1 for f in fields if f)
        completed += sum(1 for f in json_fields if f)

        total = len(fields) + len(json_fields)
        return int((completed / total) * 100)

    def to_dict(self):
        """Convert CV data to dictionary"""
        data = {
            'nom': self.nom,
            'prenom': self.prenom,
            'date_naissance': str(self.date_naissance) if self.date_naissance else '',
            'email': self.email,
            'telephone': self.telephone,
            'adresse': self.adresse,
            'titre_professionnel': self.titre_professionnel,
            'objectif': self.objectif,
            'experiences': self.experiences,
            'formations': self.formations,
            'competences': self.competences,
            'langues': self.langues,
            'centres_interet': self.centres_interet,
            'references': self.references,
            'style': self.style,
            'langue_cv': self.langue_cv,
            'html_content': self.html_content, # exposing html_content to frontend
        }
        return data


class APIKeyConfig(models.Model):
    """Model to store API key configurations (admin only)"""
    name = models.CharField(max_length=100, unique=True)
    key = models.CharField(max_length=500)
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuration API"
        verbose_name_plural = "Configurations API"

    def __str__(self):
        return self.name
