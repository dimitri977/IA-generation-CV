"""
Improved PDF Generation Service using WeasyPrint
Generates professional CV PDFs from HTML templates
"""
from django.template.loader import render_to_string
from django.conf import settings
from weasyprint import HTML, CSS
import json
from datetime import datetime


class ImprovedPDFService:
    """
    Service amélioré pour générer des CV PDF avec templates HTML professionnels
    """

    STYLES = {
        'modern': 'cv_templates/modern.html',
        'corporate': 'cv_templates/corporate.html',
        'creative': 'cv_templates/creative.html',
        'student': 'cv_templates/student.html',
        'academic': 'cv_templates/academic.html',
    }

    STYLE_DESCRIPTIONS = {
        'modern': 'Moderne - Design tech avec gradients bleus, idéal pour développeurs',
        'corporate': 'Corporate - Formel et sérieux, parfait pour les cadres',
        'creative': 'Créatif - Coloré et dynamique pour les designers et marketeurs',
        'student': 'Étudiant - Énergique et moderne pour jeunes diplômés',
        'academic': 'Académique - Classique et sobre pour chercheurs et professeurs',
    }

    def generate_cv_pdf(self, cv_data, style='modern', language='fr'):
        """
        Génère un CV PDF à partir des données structurées

        Args:
            cv_data (dict): Données du CV au format JSON
            style (str): Style de template ('modern', 'corporate', etc.)
            language (str): Langue du CV ('fr', 'en', etc.)

        Returns:
            bytes: Contenu du PDF généré
        """
        try:
            template_path = self.STYLES.get(style, self.STYLES['modern'])

            cv_data['generated_date'] = datetime.now().strftime('%d/%m/%Y')
            cv_data['style'] = style
            cv_data['language'] = language

            html_content = render_to_string(template_path, cv_data)

            pdf_file = HTML(string=html_content).write_pdf()

            print(f"[v0] PDF généré avec succès - Style: {style}, Taille: {len(pdf_file)} bytes")
            return pdf_file

        except Exception as e:
            print(f"[v0] Erreur génération PDF: {str(e)}")
            raise

    def select_template_automatically(self, cv_data):
        """
        Sélectionne le template optimal selon le profil utilisateur
        """
        titre = cv_data.get('titre_professionnel', '').lower()

        keywords_map = {
            'academic': ['chercheur', 'doctorant', 'professeur', 'enseignant', 'phd', 'postdoc', 'universite'],
            'student': ['étudiant', 'stagiaire', 'alternant', 'junior', 'débutant', 'license', 'master'],
            'creative': ['designer', 'graphiste', 'marketing', 'communication', 'créatif', 'agence', 'web'],
            'corporate': ['directeur', 'manager', 'consultant', 'avocat', 'finance', 'rh', 'cfo', 'ceo'],
            'modern': ['développeur', 'ingénieur', 'data', 'devops', 'tech', 'informatique', 'python', 'java']
        }

        for template, keywords in keywords_map.items():
            if any(keyword in titre for keyword in keywords):
                print(f"[v0] Template auto-sélectionné: {template}")
                return template

        print(f"[v0] Template par défaut utilisé: modern")
        return 'modern'  # Défaut

    def get_available_styles(self):
        """Retourne la liste des styles disponibles avec descriptions"""
        return {
            style: self.STYLE_DESCRIPTIONS.get(style, '')
            for style in self.STYLES.keys()
        }
