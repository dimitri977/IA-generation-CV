"""
PDF Generation Service for CV creation with professional designs using WeasyPrint
"""
import io
from django.template.loader import render_to_string
from weasyprint import HTML, CSS
from django.conf import settings
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, PageBreak, Frame, PageTemplate
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.pdfgen import canvas


class PDFService:
    """Service for generating professional PDF CVs with modern designs using WeasyPrint"""

    STYLES = {
        'moderne': {
            'primary': colors.HexColor('#2563eb'),
            'secondary': colors.HexColor('#1e40af'),
            'accent': colors.HexColor('#3b82f6'),
            'text': colors.HexColor('#1f2937'),
            'light': colors.HexColor('#eff6ff'),
            'medium': colors.HexColor('#dbeafe'),
            'white': colors.white,
        },
        'corporate': {
            'primary': colors.HexColor('#0f172a'),
            'secondary': colors.HexColor('#334155'),
            'accent': colors.HexColor('#0ea5e9'),
            'text': colors.HexColor('#0f172a'),
            'light': colors.HexColor('#f1f5f9'),
            'medium': colors.HexColor('#cbd5e1'),
            'white': colors.white,
        },
        'etudiant': {
            'primary': colors.HexColor('#7c3aed'),
            'secondary': colors.HexColor('#5b21b6'),
            'accent': colors.HexColor('#a78bfa'),
            'text': colors.HexColor('#1f2937'),
            'light': colors.HexColor('#f5f3ff'),
            'medium': colors.HexColor('#ddd6fe'),
            'white': colors.white,
        },
        'academique': {
            'primary': colors.HexColor('#059669'),
            'secondary': colors.HexColor('#047857'),
            'accent': colors.HexColor('#34d399'),
            'text': colors.HexColor('#1f2937'),
            'light': colors.HexColor('#ecfdf5'),
            'medium': colors.HexColor('#a7f3d0'),
            'white': colors.white,
        },
        'creatif': {
            'primary': colors.HexColor('#dc2626'),
            'secondary': colors.HexColor('#b91c1c'),
            'accent': colors.HexColor('#f87171'),
            'text': colors.HexColor('#1f2937'),
            'light': colors.HexColor('#fef2f2'),
            'medium': colors.HexColor('#fecaca'),
            'white': colors.white,
        },
    }

    TEMPLATES = {
        'moderne': 'cv_templates/modern.html',
        'corporate': 'cv_templates/corporate.html',
        'etudiant': 'cv_templates/student.html',
        'academique': 'cv_templates/academic.html',
        'creatif': 'cv_templates/creative.html',
    }

    def __init__(self):
        self.styles = getSampleStyleSheet()

    def generate(self, cv_data):
        """
        Generate professional PDF from CV data using WeasyPrint

        Args:
            cv_data: CVData model instance

        Returns:
            bytes: PDF content
        """
        if not cv_data.nom or not cv_data.prenom:
            raise ValueError("Nom et prénom requis pour générer le PDF")

        style = cv_data.style or 'moderne'
        template_path = self.TEMPLATES.get(style, self.TEMPLATES['moderne'])

        # Prepare context
        context = cv_data.to_dict()
        context['full_name'] = f"{cv_data.prenom} {cv_data.nom}"
        context['style'] = style

        try:
            # Render template to HTML
            html_string = render_to_string(template_path, context)

            # Convert to PDF using WeasyPrint
            pdf_bytes = HTML(string=html_string, base_url=settings.BASE_DIR).write_pdf()

            return pdf_bytes

        except Exception as e:
            print(f"[v0] Erreur PDF: {e}")
            raise

    def _create_styles(self, color_scheme):
        """Create custom paragraph styles with modern typography"""
        styles = {}

        styles['name'] = ParagraphStyle(
            'name',
            parent=self.styles['Heading1'],
            fontSize=32,
            textColor=color_scheme['primary'],
            spaceAfter=4,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            leading=36,
        )

        styles['title'] = ParagraphStyle(
            'title',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=color_scheme['secondary'],
            spaceAfter=8,
            alignment=TA_CENTER,
            fontName='Helvetica',
            leading=20,
        )

        styles['section_title'] = ParagraphStyle(
            'section_title',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=color_scheme['primary'],
            spaceBefore=8,
            spaceAfter=8,
            fontName='Helvetica-Bold',
            leading=18,
        )

        styles['subsection'] = ParagraphStyle(
            'subsection',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=color_scheme['text'],
            spaceBefore=4,
            spaceAfter=2,
            fontName='Helvetica-Bold',
            leading=16,
        )

        styles['body'] = ParagraphStyle(
            'body',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=color_scheme['text'],
            alignment=TA_JUSTIFY,
            spaceAfter=6,
            fontName='Helvetica',
            leading=14,
        )

        styles['small'] = ParagraphStyle(
            'small',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#6b7280'),
            fontName='Helvetica',
            leading=12,
        )

        styles['contact'] = ParagraphStyle(
            'contact',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=color_scheme['text'],
            alignment=TA_CENTER,
            fontName='Helvetica',
            leading=14,
        )

        styles['highlight'] = ParagraphStyle(
            'highlight',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=color_scheme['text'],
            alignment=TA_JUSTIFY,
            fontName='Helvetica',
            leading=15,
            leftIndent=10,
            rightIndent=10,
        )

        return styles

    def _create_modern_header(self, cv_data, styles, color_scheme):
        """Create modern CV header with colored background"""
        # Create header content
        name = f"{cv_data.prenom} {cv_data.nom}".upper()

        header_data = [[Paragraph(name, styles['name'])]]

        if cv_data.titre_professionnel:
            header_data.append([Paragraph(cv_data.titre_professionnel, styles['title'])])

        # Contact info
        contact_items = []
        if cv_data.email:
            contact_items.append(f"✉ {cv_data.email}")
        if cv_data.telephone:
            contact_items.append(f"☎ {cv_data.telephone}")
        if cv_data.adresse:
            contact_items.append(f"📍 {cv_data.adresse}")

        if contact_items:
            contact_text = "  |  ".join(contact_items)
            header_data.append([Spacer(1, 0.2*cm)])
            header_data.append([Paragraph(contact_text, styles['contact'])])

        header_table = Table(header_data, colWidths=[18*cm])
        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, -1), color_scheme['light']),
            ('TOPPADDING', (0, 0), (-1, -1), 15),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))

        return header_table

    def _create_section_header(self, title, styles, color_scheme):
        """Create modern section header with underline"""
        data = [[Paragraph(title, styles['section_title'])]]
        table = Table(data, colWidths=[18*cm])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEBELOW', (0, 0), (-1, -1), 2, color_scheme['primary']),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        return table

    def _create_highlight_box(self, text, styles, color_scheme):
        """Create highlighted box for objective"""
        data = [[Paragraph(text, styles['highlight'])]]
        table = Table(data, colWidths=[17*cm])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BACKGROUND', (0, 0), (-1, -1), color_scheme['light']),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 15),
            ('RIGHTPADDING', (0, 0), (-1, -1), 15),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('BOX', (0, 0), (-1, -1), 1, color_scheme['medium']),
        ]))
        return table

    def _create_modern_experience_item(self, exp, styles, color_scheme):
        """Create modern experience item with timeline feel"""
        elements = []

        title = exp.get('poste', 'Poste non spécifié')
        company = exp.get('entreprise', '')
        dates = exp.get('dates', '')
        description = exp.get('description', '')

        header_row = []
        left_content = f"<b>{title}</b>"
        if company:
            left_content += f"<br/><font color='#{color_scheme['secondary'].hexval()[2:]}'>{company}</font>"

        header_row.append(Paragraph(left_content, styles['body']))

        if dates:
            date_style = ParagraphStyle(
                'date_style',
                parent=styles['small'],
                alignment=TA_RIGHT,
                textColor=color_scheme['secondary']
            )
            header_row.append(Paragraph(f"<i>{dates}</i>", date_style))
        else:
            header_row.append(Paragraph("", styles['small']))

        exp_table = Table([header_row], colWidths=[13*cm, 4.5*cm])
        exp_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))

        elements.append(exp_table)
        elements.append(Spacer(1, 0.15*cm))

        if description:
            desc_para = Paragraph(f"• {description}", styles['body'])
            elements.append(desc_para)

        elements.append(Spacer(1, 0.3*cm))

        return elements

    def _create_modern_formation_item(self, formation, styles, color_scheme):
        """Create modern formation item"""
        elements = []

        diplome = formation.get('diplome', 'Diplôme non spécifié')
        etablissement = formation.get('etablissement', '')
        annee = formation.get('annee', '')

        header_row = []
        left_content = f"<b>{diplome}</b>"
        if etablissement:
            left_content += f"<br/><font color='#{color_scheme['secondary'].hexval()[2:]}'>{etablissement}</font>"

        header_row.append(Paragraph(left_content, styles['body']))

        if annee:
            date_style = ParagraphStyle(
                'date_style',
                parent=styles['small'],
                alignment=TA_RIGHT,
                textColor=color_scheme['secondary']
            )
            header_row.append(Paragraph(f"<i>{annee}</i>", date_style))
        else:
            header_row.append(Paragraph("", styles['small']))

        form_table = Table([header_row], colWidths=[13*cm, 4.5*cm])
        form_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))

        elements.append(form_table)
        elements.append(Spacer(1, 0.3*cm))

        return elements

    def _create_modern_skills_section(self, competences, styles, color_scheme):
        """Create skills section with visual chips"""
        if isinstance(competences, list):
            skills_list = [str(c) for c in competences]
        else:
            skills_list = [s.strip() for s in str(competences).split(',')]

        # Create chips in rows
        chip_rows = []
        current_row = []
        row_width = 0

        for skill in skills_list:
            skill_width = len(skill) * 0.25  # Approximate width
            if row_width + skill_width > 17 and current_row:
                chip_rows.append(current_row[:])
                current_row = []
                row_width = 0

            # Create skill chip
            skill_style = ParagraphStyle(
                'skill_chip',
                parent=styles['body'],
                fontSize=9,
                textColor=color_scheme['primary'],
                alignment=TA_CENTER,
            )
            current_row.append(Paragraph(skill, skill_style))
            row_width += skill_width

        if current_row:
            chip_rows.append(current_row)

        # Create table with chips
        skill_table = Table(chip_rows, colWidths=None)
        skill_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), color_scheme['light']),
            ('TEXTCOLOR', (0, 0), (-1, -1), color_scheme['primary']),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
            ('BOX', (0, 0), (-1, -1), 1, color_scheme['medium']),
            ('INNERGRID', (0, 0), (-1, -1), 1, color_scheme['medium']),
        ]))

        return skill_table

    def _create_modern_languages_section(self, langues, styles, color_scheme):
        """Create languages section with level bars"""
        if isinstance(langues, list):
            lang_rows = []
            for lang in langues:
                if isinstance(lang, dict):
                    name = lang.get('langue', lang.get('name', 'Langue'))
                    level = lang.get('niveau', lang.get('level', ''))

                    # Create row with language name and level
                    lang_style = ParagraphStyle('lang', parent=styles['body'], fontSize=10)
                    level_style = ParagraphStyle('level', parent=styles['small'], alignment=TA_RIGHT)

                    lang_rows.append([
                        Paragraph(f"<b>{name}</b>", lang_style),
                        Paragraph(level, level_style)
                    ])
                else:
                    lang_rows.append([Paragraph(str(lang), styles['body']), Paragraph("", styles['small'])])

            if lang_rows:
                lang_table = Table(lang_rows, colWidths=[10*cm, 7.5*cm])
                lang_table.setStyle(TableStyle([
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                    ('LEFTPADDING', (0, 0), (-1, -1), 0),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                ]))
                return lang_table

        # Fallback
        languages_text = str(langues)
        return Paragraph(languages_text, styles['body'])

    def _create_interests_section(self, centres_interet, styles, color_scheme):
        """Create interests section with bullets"""
        if isinstance(centres_interet, list):
            interests_text = " • ".join(str(c) for c in centres_interet)
        else:
            interests_text = str(centres_interet)

        interest_para = Paragraph(interests_text, styles['body'])

        data = [[interest_para]]
        table = Table(data, colWidths=[17*cm])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BACKGROUND', (0, 0), (-1, -1), color_scheme['light']),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 15),
            ('RIGHTPADDING', (0, 0), (-1, -1), 15),
        ]))
        return table


class PDFDebugger:
    """Helper class for debugging PDF generation"""

    @staticmethod
    def compare_data(cv_data):
        """Compare extracted data vs what will appear in PDF"""
        required_fields = ['nom', 'prenom', 'email', 'titre_professionnel']
        missing = [f for f in required_fields if not getattr(cv_data, f, None)]

        return {
            'missing_fields': missing,
            'completion': cv_data.get_completion_percentage(),
            'has_experiences': bool(cv_data.experiences),
            'has_formations': bool(cv_data.formations),
            'has_competences': bool(cv_data.competences),
        }
