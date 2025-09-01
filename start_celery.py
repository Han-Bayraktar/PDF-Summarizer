#!/usr/bin/env python3
"""
Celery worker başlatma script'i - Windows için
Kullanım: python start_celery.py
"""

import os
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    os.environ.setdefault('FORKED_BY_MULTIPROCESSING', '1')

    logger.info("Celery worker başlatılıyor...")
    logger.info("Redis bağlantısı kontrol ediliyor...")

    try:
        import redis

        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        logger.info("✅ Redis bağlantısı başarılı")
    except Exception as e:
        logger.error(f"❌ Redis bağlantı hatası: {e}")
        logger.error("Redis sunucusunun çalıştığından emin olun:")
        logger.error("   docker run -d -p 6379:6379 redis:alpine")
        sys.exit(1)

    try:
        logger.info("Celery uygulaması yükleniyor...")
        from app.celery_app import celery

        logger.info("Task'lar yükleniyor...")
        from app.summarizer import summarize_pdf_task

        logger.info("✅ Tüm modüller başarıyla yüklendi")

        logger.info("Worker başlatılıyor...")
        logger.info("Worker'ı durdurmak için Ctrl+C kullanın")

        celery.worker_main([
            'worker',
            '--loglevel=info',
            '--concurrency=1',
            '--pool=solo',
            '--without-gossip',
            '--without-mingle',
            '--without-heartbeat'
        ])

    except KeyboardInterrupt:
        logger.info("\n✅ Celery worker güvenli şekilde durduruldu.")
        sys.exit(0)
    except ImportError as e:
        logger.error(f"❌ Import hatası: {e}")
        logger.error("Lütfen tüm bağımlılıkların yüklü olduğundan emin olun.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Celery worker hatası: {e}")
        logger.error("Detaylı hata bilgisi için loglara bakın.")
        sys.exit(1)