"""
URL configuration for CV App
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home & Authentication
    path('', views.home, name='home'),
    path('login/', auth_views.LoginView.as_view(template_name='cv_app/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),

    # Chat Interface
    path('chat/', views.chat_view, name='chat'),
    path('chat/<int:conversation_id>/', views.chat_view, name='chat_detail'),
    path('chat/new/', views.new_conversation, name='new_conversation'),

    # API Endpoints
    path('api/send-message/', views.send_message, name='send_message'),
    path('api/speech-to-text/', views.speech_to_text, name='speech_to_text'),
    path('api/translate/', views.translate_text, name='translate_text'),
    path('api/generate-cv/', views.generate_cv, name='generate_cv'),
    path('api/download-cv/<int:cv_id>/', views.download_cv, name='download_cv'),
    path('api/cv-preview/<int:conversation_id>/', views.get_cv_preview, name='get_cv_preview'),
    path('api/cv/<int:cv_id>/update-style/', views.update_cv_style, name='update_cv_style'),
    path('api/update-cv-html/<int:cv_id>/', views.update_cv_html, name='update_cv_html'),

    path('select-model/<int:conversation_id>/', views.select_cv_model, name='select_cv_model'),

    # History & Management
    path('history/', views.history_view, name='history'),
    path('cv/<int:cv_id>/', views.cv_preview, name='cv_preview'),
    path('cv/<int:cv_id>/delete/', views.delete_cv, name='delete_cv'),
    path('conversation/<int:conversation_id>/delete/', views.delete_conversation, name='delete_conversation'),
]
