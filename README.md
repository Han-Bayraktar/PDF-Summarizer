# 📄 PDF Summarizer  

> A modern web app to **summarize PDF files** using **Flask, Celery, Redis, and LLaMA 3.1 8B**.  
> INFO: It takes around 15 minutes to summarize around 40 paged plain text pdf on a 4GB vram 16 GB ram and i5 10th gen cpu system. Better system recommended for quicker responses. If you have a high end PC you can try LLaMa 3.1:70B or different high end models.
[➡️ **Go to Türkçe Version**](#-pdf-özetleyici)  

---

## ✨ Features  

- 📂 Upload and extract text from PDF (up to **100 pages**)  
- 🤖 Smart summarization with **LLaMA 3.1 8B**  
- 📥 Download the summary as a new PDF  
- ⚡ Asynchronous processing with **Celery** for performance  
- 📊 Real-time progress tracking  
- 🎨 Modern and user-friendly interface  
- 🖱️ Drag & Drop file upload  

---

## 🖥️ Requirements  

### System  
- Python 3.8+  
- Redis Server  
- Ollama + LLaMA 3.1 8B model  

### Python Packages  
```bash
pip install -r requirements.txt
```

---

## ⚙️ Installation  

### 1. Clone the project  
```bash
git clone <project-url>
cd pdf-summarizer
```

### 2. Create a virtual environment  
```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scriptsctivate      # Windows
```

### 3. Install dependencies  
```bash
pip install -r requirements.txt
```

### 4. Install & start Redis  

**Ubuntu/Debian**  
```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

**macOS (Homebrew)**  
```bash
brew install redis
brew services start redis
```

**Windows (Docker)**  
```bash
docker run -d -p 6379:6379 redis:alpine
```

### 5. Install Ollama & LLaMA 3.1 8B  

**Ollama**  
```bash
# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# macOS
brew install ollama

# Windows → download from ollama.ai
```

**Pull the model**  
```bash
ollama pull llama3.1:8b
```

---

## 🚀 Running the App  

1. Check Redis  
```bash
redis-cli ping
# Expect PONG
```

2. Start Ollama  
```bash
ollama serve
```

3. Start Celery Worker (new terminal)  
```bash
python start_celery.py
```

4. Start Flask App (new terminal)  
```bash
python run.py
```

5. Open in browser → [http://localhost:5000](http://localhost:5000)  

---

## 🛠️ Usage  

1. Upload a PDF in the web interface  
2. Click **"Summarize PDF"**  
3. Wait until the process is finished (progress bar visible)  
4. Download the summarized PDF  

---

## 📂 Project Structure  

```
pdf-summarizer/
├── app/
│   ├── __init__.py
│   ├── celery_app.py
│   ├── pdf_utils.py
│   ├── summarizer.py
│   ├── routes.py
│   └── templates/
│       └── index.html
├── uploads/       # Temporary PDF uploads
├── summaries/     # Generated summaries
├── run.py
├── start_celery.py
├── requirements.txt
└── README.md
```

---

## 🔗 API Endpoints  

- `GET/POST /` → Homepage & PDF upload  
- `GET /status/<task_id>` → Check task status  
- `GET /download/<filename>` → Download summary PDF  
- `GET /api/health` → Health check  

---

## ⚙️ Configuration  

Environment Variables (optional):  
```bash
export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/0"
export SECRET_KEY="your-secret-key"
```

---

## 🐞 Troubleshooting  

- **Redis not working** → `redis-cli ping`  
- **Model not found** → `ollama list` then `ollama pull llama3.1:8b`  
- **Celery worker issues** → Run with debug:  
  ```bash
  celery -A app.celery_app worker --loglevel=debug
  ```
- **PDF errors** → Ensure file is not corrupted, <16MB, <100 pages  

---

## ⚡ Performance Tips  

- Increase Celery workers → `--concurrency=4`  
- Use separate Redis DBs  
- Adjust chunk size in `pdf_utils.py` for large PDFs  

---

## 🔒 Security  

- Change `SECRET_KEY` in production  
- Secure Redis configuration  
- Set file upload limits  
- Use HTTPS  

---

## 📜 License  

MIT License  

---

## 🤝 Contributing  

1. Fork the repo  
2. Create a feature branch → `git checkout -b feature/amazing-feature`  
3. Commit changes → `git commit -m 'Add amazing feature'`  
4. Push → `git push origin feature/amazing-feature`  
5. Create a Pull Request  

---

---

# 🇹🇷 PDF Özetleyici  

> **Flask, Celery, Redis ve LLaMA 3.1 8B** kullanarak PDF dosyalarını özetleyen modern web uygulaması.  

---

## ✨ Özellikler  

- 📂 PDF yükleme ve metin çıkarma (**100 sayfa sınırı**)  
- 🤖 **LLaMA 3.1 8B** ile akıllı özetleme  
- 📥 Özeti yeni PDF olarak indirme  
- ⚡ **Celery** ile asenkron işlem  
- 📊 Gerçek zamanlı ilerleme takibi  
- 🎨 Modern ve kullanıcı dostu arayüz  
- 🖱️ Drag & Drop dosya yükleme  

---

## 🖥️ Gereksinimler  

### Sistem  
- Python 3.8+  
- Redis Server  
- Ollama + LLaMA 3.1 8B modeli  

### Python Paketleri  
```bash
pip install -r requirements.txt
```

---

## ⚙️ Kurulum  

1. Projeyi klonla  
```bash
git clone <proje-url>
cd pdf-summarizer
```

2. Sanal ortam oluştur  
```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scriptsctivate      # Windows
```

3. Bağımlılıkları yükle  
```bash
pip install -r requirements.txt
```

4. Redis’i yükle ve başlat (Ubuntu/Debian, macOS veya Windows/Docker için)  

5. Ollama’yı yükle ve **LLaMA 3.1 8B** modelini indir  
```bash
ollama pull llama3.1:8b
```

---

## 🚀 Çalıştırma  

1. Redis çalışıyor mu kontrol et: `redis-cli ping`  
2. Ollama servisini başlat: `ollama serve`  
3. Celery Worker başlat: `python start_celery.py`  
4. Flask uygulamasını başlat: `python run.py`  
5. Tarayıcıda aç: [http://localhost:5000](http://localhost:5000)  

---

## 🛠️ Kullanım  

1. Web arayüzünden PDF yükle  
2. "PDF’i Özetle" butonuna tıkla  
3. İşlem tamamlanana kadar bekle (ilerleme çubuğu görünecek)  
4. Özet tamamlandığında indir  

---

## 📂 Dosya Yapısı  

```
pdf-summarizer/
├── app/
│   ├── __init__.py
│   ├── celery_app.py
│   ├── pdf_utils.py
│   ├── summarizer.py
│   ├── routes.py
│   └── templates/
│       └── index.html
├── uploads/       # Yüklenen PDF’ler
├── summaries/     # Özet PDF’ler
├── run.py
├── start_celery.py
├── requirements.txt
└── README.md
```

---

## 🔗 API Uç Noktaları  

- `GET/POST /` → Ana sayfa ve PDF yükleme  
- `GET /status/<task_id>` → Görev durumu kontrolü  
- `GET /download/<filename>` → Özet PDF indirme  
- `GET /api/health` → Sağlık kontrolü  

---

## ⚙️ Konfigürasyon  

Opsiyonel ortam değişkenleri:  
```bash
export CELERY_BROKER_URL="redis://localhost:6379/0"
export CELERY_RESULT_BACKEND="redis://localhost:6379/0"
export SECRET_KEY="your-secret-key"
```

---

## 🐞 Sorun Giderme  

- **Redis bağlantı hatası** → `redis-cli ping`  
- **Ollama modeli bulunamadı** → `ollama list` ardından `ollama pull llama3.1:8b`  
- **Celery çalışmıyor** → Debug ile çalıştır:  
  ```bash
  celery -A app.celery_app worker --loglevel=debug
  ```
- **PDF işleme hatası** → Dosya sağlam mı, <16MB ve <100 sayfa mı kontrol et  

---

## ⚡ Performans İpuçları  

- Celery worker sayısını artır: `--concurrency=4`  
- Redis için farklı veritabanları kullan  
- Büyük PDF’ler için `pdf_utils.py` içindeki chunk boyutunu ayarla  

---

## 🔒 Güvenlik  

- Üretimde `SECRET_KEY` değiştir  
- Redis’i güvenli konfigürasyonla çalıştır  
- Dosya yükleme limitlerini ayarla  
- HTTPS kullan  

---

## 📜 Lisans  

MIT License  

---

## 🤝 Katkıda Bulunma  

1. Fork et  
2. Branch oluştur → `git checkout -b feature/amazing-feature`  
3. Commit yap → `git commit -m 'Yeni özellik eklendi'`  
4. Push et → `git push origin feature/amazing-feature`  
5. Pull Request aç  

---
