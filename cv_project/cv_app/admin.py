"""
Admin configuration for CV Generation AI
"""
from django.contrib import admin
from .models import Conversation, Message, CVData, APIKeyConfig


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'language', 'is_completed', 'created_at', 'updated_at']
    list_filter = ['is_completed', 'language', 'created_at']
    search_fields = ['title', 'user__username', 'user__email']
    inlines = [MessageInline]
    date_hierarchy = 'created_at'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['get_conversation_title', 'role', 'short_content', 'is_voice_input', 'created_at']
    list_filter = ['role', 'is_voice_input', 'created_at']
    search_fields = ['content', 'conversation__title']

    def get_conversation_title(self, obj):
        return obj.conversation.title

    get_conversation_title.short_description = 'Conversation'

    def short_content(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content

    short_content.short_description = 'Contenu'


@admin.register(CVData)
class CVDataAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'titre_professionnel', 'style', 'langue_cv', 'completion', 'updated_at']
    list_filter = ['style', 'langue_cv', 'created_at']
    search_fields = ['nom', 'prenom', 'email', 'titre_professionnel']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Informations Personnelles', {
            'fields': ('nom', 'prenom', 'date_naissance', 'email', 'telephone', 'adresse', 'photo')
        }),
        ('Informations Professionnelles', {
            'fields': ('titre_professionnel', 'objectif', 'experiences', 'formations', 'competences')
        }),
        ('Autres Informations', {
            'fields': ('langues', 'centres_interet', 'references')
        }),
        ('Paramètres CV', {
            'fields': ('style', 'langue_cv', 'pdf_file')
        }),
        ('Métadonnées', {
            'fields': ('conversation', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_full_name(self, obj):
        return f"{obj.prenom} {obj.nom}"

    get_full_name.short_description = 'Nom complet'

    def completion(self, obj):
        return f"{obj.get_completion_percentage()}%"

    completion.short_description = 'Complétion'


@admin.register(APIKeyConfig)
class APIKeyConfigAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'updated_at']
    list_filter = ['is_active']
    search_fields = ['name', 'description']
