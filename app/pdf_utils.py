import PyPDF2
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
import os
import requests
from datetime import datetime
import re


def setup_fonts():
    """Türkçe karakter desteği için fontları ayarla"""
    try:
        font_dir = os.path.join(os.getcwd(), 'fonts')
        os.makedirs(font_dir, exist_ok=True)

        font_path = os.path.join(font_dir, 'DejaVuSans.ttf')
        font_bold_path = os.path.join(font_dir, 'DejaVuSans-Bold.ttf')

        if not os.path.exists(font_path):
            print("DejaVu Sans font indiriliyor...")
            font_url = "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans.ttf"
            response = requests.get(font_url, timeout=30)
            with open(font_path, 'wb') as f:
                f.write(response.content)

        if not os.path.exists(font_bold_path):
            print("DejaVu Sans Bold font indiriliyor...")
            font_bold_url = "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans-Bold.ttf"
            response = requests.get(font_bold_url, timeout=30)
            with open(font_bold_path, 'wb') as f:
                f.write(response.content)

        pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))
        pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', font_bold_path))

        addMapping('DejaVuSans', 0, 0, 'DejaVuSans')  # Normal
        addMapping('DejaVuSans', 1, 0, 'DejaVuSans-Bold')  # Bold

        return True

    except Exception as e:
        print(f"Font kurulum hatası: {e}")
        print("Sistem fontları kullanılacak...")
        return False


def extract_text_from_pdf(pdf_path):
    try:
        text = ""
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)

            max_pages = min(len(reader.pages), 100)

            for i in range(max_pages):
                page = reader.pages[i]
                page_text = page.extract_text()
                if page_text:
                    text += f"\n--- Sayfa {i + 1} ---\n"
                    text += page_text

        if not text.strip():
            return "Couldn't extract text out of PDF. File might be damaged or encrypted."

        return text

    except Exception as e:
        return f"PDF read error: {str(e)}"


def parse_and_format_summary(summary_text):
    """Özet metnini başlıklar ve paragraflar halinde organize et"""

    lines = [line.strip() for line in summary_text.split('\n') if line.strip()]

    formatted_content = []
    current_paragraph = []

    for line in lines:

        is_potential_header = (
                len(line) < 100 and
                (line.isupper() or
                 line.istitle() or
                 line.endswith(':') or
                 any(keyword in line.lower() for keyword in [
                     'giriş', 'sonuç', 'özet', 'bölüm', 'kısım',
                     'introduction', 'conclusion', 'summary', 'chapter'
                 ]))
        )

        if is_potential_header and current_paragraph:

            if current_paragraph:
                formatted_content.append({
                    'type': 'paragraph',
                    'content': ' '.join(current_paragraph)
                })
                current_paragraph = []

            formatted_content.append({
                'type': 'header',
                'content': line.rstrip(':')
            })
        else:
            current_paragraph.append(line)

    if current_paragraph:
        formatted_content.append({
            'type': 'paragraph',
            'content': ' '.join(current_paragraph)
        })

    if not any(item['type'] == 'header' for item in formatted_content):
        formatted_content = auto_create_sections(summary_text)

    return formatted_content


def auto_create_sections(text):
    """Otomatik başlık ve paragraf oluştur"""

    sentences = [s.strip() + '.' for s in text.split('.') if s.strip()]

    sections = []
    current_section = []
    sentence_count = 0

    for sentence in sentences:
        current_section.append(sentence)
        sentence_count += 1

        if sentence_count >= 8 and len(' '.join(current_section)) > 500:

            first_sentence = current_section[0]
            header = create_header_from_sentence(first_sentence)

            sections.append({
                'type': 'header',
                'content': header
            })

            sections.append({
                'type': 'paragraph',
                'content': ' '.join(current_section)
            })

            current_section = []
            sentence_count = 0

    if current_section:
        header = create_header_from_sentence(current_section[0])
        sections.append({'type': 'header', 'content': header})
        sections.append({'type': 'paragraph', 'content': ' '.join(current_section)})

    return sections


def create_header_from_sentence(sentence):
    """Cümleden başlık oluştur"""

    words = sentence.split()[:5]
    header = ' '.join(words)

    header = header.rstrip('.').title()

    if len(header) > 50:
        header = header[:47] + "..."

    return header


def create_summary_pdf(summary_text, output_path, original_filename):
    try:
        font_available = setup_fonts()

        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=60,
            leftMargin=60,
            topMargin=60,
            bottomMargin=60
        )

        styles = getSampleStyleSheet()

        if font_available:
            font_name = 'DejaVuSans'
            font_name_bold = 'DejaVuSans-Bold'
        else:
            try:
                if os.name == 'nt':
                    pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
                    pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))
                    font_name = 'Arial'
                    font_name_bold = 'Arial-Bold'
                else:
                    font_name = 'Helvetica'
                    font_name_bold = 'Helvetica-Bold'
            except:
                font_name = 'Helvetica'
                font_name_bold = 'Helvetica-Bold'

        title_style = ParagraphStyle(
            'DocumentTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            spaceBefore=0,
            alignment=1,  # Center
            textColor='darkblue',
            fontName=font_name_bold
        )

        header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=15,
            spaceBefore=20,
            alignment=0,  # Left
            textColor='blue',
            fontName=font_name_bold,
            borderWidth=1,
            borderColor='lightblue',
            borderPadding=8,
            backColor='#f0f8ff'
        )

        paragraph_style = ParagraphStyle(
            'ContentParagraph',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=15,
            spaceBefore=5,
            alignment=4,  # Justify
            leftIndent=15,
            rightIndent=15,
            fontName=font_name,
            leading=16,
            firstLineIndent=20
        )

        info_style = ParagraphStyle(
            'InfoText',
            parent=styles['Normal'],
            fontSize=10,
            spaceAfter=20,
            alignment=0,
            fontName=font_name,
            textColor='gray'
        )

        story = []

        title = f"PDF Özeti: {original_filename}"
        story.append(Paragraph(title, title_style))

        date_text = f"Özet Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        story.append(Paragraph(date_text, info_style))
        story.append(Spacer(1, 10))

        formatted_content = parse_and_format_summary(summary_text)

        for item in formatted_content:
            if item['type'] == 'header':

                clean_header = (item['content']
                                .replace('&', '&amp;')
                                .replace('<', '&lt;')
                                .replace('>', '&gt;'))

                story.append(Paragraph(clean_header, header_style))

            elif item['type'] == 'paragraph':

                clean_paragraph = (item['content']
                                   .replace('&', '&amp;')
                                   .replace('<', '&lt;')
                                   .replace('>', '&gt;'))

                story.append(Paragraph(clean_paragraph, paragraph_style))
                story.append(Spacer(1, 8))

        doc.build(story)

        print(f"PDF başarıyla oluşturuldu: {output_path}")
        return True

    except Exception as e:
        print(f"PDF oluşturma hatası: {str(e)}")
        return False


def get_pdf_info(pdf_path):
    try:
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)

            info = {
                'page_count': len(reader.pages),
                'title': reader.metadata.title if reader.metadata and reader.metadata.title else 'Unknown',
                'author': reader.metadata.author if reader.metadata and reader.metadata.author else 'Unknown',
                'subject': reader.metadata.subject if reader.metadata and reader.metadata.subject else 'Unknown',
                'file_size': os.path.getsize(pdf_path)
            }

            return info

    except Exception as e:
        return {'error': f"PDF info couldn't get received: {str(e)}"}