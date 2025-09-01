from .pdf_utils import extract_text_from_pdf, create_summary_pdf, get_pdf_info
from .celery_app import celery
from celery import current_task
import ollama
import os
from datetime import datetime
from langdetect import detect


@celery.task(bind=True)
def summarize_pdf_task(self, pdf_path, original_filename):
    try:
        self.update_state(state='PROGRESS', meta={'status': 'PDF okunuyor...', 'progress': 5})

        text = extract_text_from_pdf(pdf_path)
        if text.startswith("PDF"):
            return {'error': text}

        pdf_info = get_pdf_info(pdf_path)

        try:
            lang = detect(text[:1000]) if text.strip() else "en"
        except:
            lang = "en"

        lang_map = {
            "tr": "Türkçe",
            "en": "İngilizce",
            "de": "Almanca",
            "fr": "Fransızca",
            "es": "İspanyolca"
        }
        lang_name = lang_map.get(lang, "orijinal dilinde")

        self.update_state(state='PROGRESS', meta={'status': 'Metin özeti hazırlanıyor...', 'progress': 20})

        original_length = len(text)

        target_summary_ratio = 0.40
        target_summary_chars = max(4000, int(original_length * target_summary_ratio))
        estimated_tokens = int(target_summary_chars / 2) + 500

        max_input_size = 15000

        if len(text) <= max_input_size:

            self.update_state(state='PROGRESS', meta={'status': 'Özet oluşturuluyor...', 'progress': 40})

            final_summary = create_single_summary(text, lang_name, target_summary_chars, estimated_tokens)

        else:

            text_sections = smart_chunk_text(text, max_input_size)
            section_summaries = []

            total_sections = len(text_sections)

            for i, section in enumerate(text_sections):
                progress = 40 + int((i / total_sections) * 40)
                self.update_state(
                    state='PROGRESS',
                    meta={
                        'status': f'Bölüm {i + 1}/{total_sections} özetleniyor...',
                        'progress': progress
                    }
                )

                section_target = max(1000, int(len(section) * 0.45))
                section_tokens = int(section_target / 2) + 300

                section_summary = create_single_summary(section, lang_name, section_target, section_tokens)
                section_summaries.append(section_summary)

            self.update_state(state='PROGRESS', meta={'status': 'Bölümler birleştiriliyor...', 'progress': 85})

            combined_text = "\n\n".join(section_summaries)
            final_summary = create_single_summary(
                combined_text,
                lang_name,
                target_summary_chars,
                estimated_tokens,
                is_final=True
            )

        self.update_state(state='PROGRESS', meta={'status': 'PDF oluşturuluyor...', 'progress': 95})

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_filename = f"ozet_{original_filename.rsplit('.', 1)[0]}_{timestamp}.pdf"
        summary_path = os.path.join('summaries', summary_filename)

        success = create_summary_pdf(final_summary, summary_path, original_filename)

        if not success:
            return {'error': 'PDF özeti oluşturulamadı'}

        try:
            os.remove(pdf_path)
        except:
            pass

        self.update_state(state='PROGRESS', meta={'status': 'Tamamlandı!', 'progress': 100})

        return {
            'success': True,
            'summary': final_summary,
            'pdf_path': summary_path,
            'pdf_filename': summary_filename,
            'original_info': pdf_info,
            'summary_stats': {
                'original_length': original_length,
                'summary_length': len(final_summary),
                'compression_ratio': round(len(final_summary) / original_length * 100, 1),
                'chunks_processed': len(text_sections) if len(text) > max_input_size else 1,
                'detected_language': lang
            }
        }

    except Exception as e:
        self.update_state(state='FAILURE', meta={'error': f"Genel hata: {str(e)}"})
        return {'error': f"Genel hata: {str(e)}"}


def smart_chunk_text(text, max_size):
    """Metni mantıklı bölümlere ayır"""
    if len(text) <= max_size:
        return [text]

    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        if len(paragraph) > max_size:
            sentences = [s.strip() for s in paragraph.split('.') if s.strip()]

            for sentence in sentences:
                if len(current_chunk + sentence) < max_size:
                    current_chunk += sentence + ". "
                else:
                    if current_chunk:
                        chunks.append(current_chunk.strip())
                    current_chunk = sentence + ". "
        else:
            if len(current_chunk + paragraph) < max_size:
                current_chunk += paragraph + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = paragraph + "\n\n"

    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks


def create_single_summary(text, lang_name, target_chars, max_tokens, is_final=False):
    """Tek bir metin parçası için özet oluştur"""

    if is_final:
        prompt = f"""Aşağıdaki bölüm özetlerini tek bir kapsamlı, detaylı ve uzun özet haline getir.

ÇÖKEN ÖNEMLİ GEREKSINIMLER:
- Bu özet en az {target_chars} karakter uzunluğunda OLMALI
- Tekrarları tamamen kaldır - aynı bilgiyi iki kez yazma
- Her ana konuyu detaylarıyla açıkla ve ayrı paragraf yap
- Alt konuları, örnekleri, sayısal verileri, isimleri dahil et
- Giriş-gelişme-sonuç yapısını kullan
- Önemli detayları atlama, sadece özetleme
- Dil: {lang_name}

Bölüm özetleri:
{text}

UZUN VE DETAYLI ÖZET:"""

    else:
        prompt = f"""Aşağıdaki metni {lang_name} olarak çok detaylı şekilde özetle.

KRITIK GEREKSINIMLER:
- Bu özet en az {target_chars} karakter uzunluğunda OLMALI
- Tüm önemli konuları, alt konuları, detayları dahil et
- İsimleri, tarihleri, sayısal verileri, örnekleri koru
- Her ana konu için detaylı paragraflar oluştur  
- Önemli hiçbir bilgiyi atlama
- Sadece çok tekrarlayan detayları çıkar
- Giriş, ana bölümler, sonuç yapısını kullan

Metin:
{text}

UZUN VE DETAYLI ÖZET:"""

    try:
        response = ollama.chat(
            model="llama3.1:8b",
            messages=[{"role": "user", "content": prompt}],
            options={
                "temperature": 0.3,
                "top_p": 0.9,
                "max_tokens": max_tokens,
                "repeat_penalty": 1.2,
                "timeout": 180,
                "num_predict": max_tokens
            }
        )

        summary = response.get("message", {}).get("content", "").strip()

        summary = clean_summary_text(summary)

        return summary

    except Exception as e:
        raise Exception(f"LLaMA model hatası: {str(e)}")


def clean_summary_text(text):
    """Özet metnini temizle ve optimize et"""

    lines = text.split('\n')
    cleaned_lines = []

    for line in lines:
        line = line.strip()
        if line and not line.startswith(('Özet:', 'Summary:', 'Özetle:', 'Metin:')):
            cleaned_lines.append(line)

    text = '\n'.join(cleaned_lines)

    import re
    text = re.sub(r'\n\s*\n', '\n\n', text)  # Çoklu boş satırları düzelt
    text = re.sub(r' +', ' ', text)  # Çoklu boşlukları düzelt

    return text.strip()