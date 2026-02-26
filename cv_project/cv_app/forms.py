"""
Forms for CV Generation AI
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CVData


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True, label="Prénom")
    last_name = forms.CharField(max_length=100, required=True, label="Nom")
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class CVStyleForm(forms.Form):
    STYLE_CHOICES = [
        ('moderne', 'Moderne'),
        ('corporate', 'Corporate'),
        ('etudiant', 'Étudiant'),
        ('academique', 'Académique'),
        ('creatif', 'Créatif'),
    ]
    
    LANGUAGE_CHOICES = [
        ('fr', 'Français'),
        ('en', 'Anglais'),
        ('es', 'Espagnol'),
        ('de', 'Allemand'),
        ('ewondo', 'Ewondo'),
        ('duala', 'Douala'),
        ('fulfulde', 'Fulfulde'),
        ('bamileke', 'Bamiléké'),
    ]
    
    style = forms.ChoiceField(choices=STYLE_CHOICES, label="Style du CV")
    language = forms.ChoiceField(choices=LANGUAGE_CHOICES, label="Langue du CV")
