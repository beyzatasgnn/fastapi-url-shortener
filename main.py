# main.py

from fastapi import FastAPI, HTTPException, Request, status, Depends
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
import random
import string
from database import SessionLocal, URL, create_db_tables

# --- Uygulama Başlatılıyor ---
app = FastAPI(
    title="Dayanıklı URL Kısaltıcı API (SQLite)",
    description="FastAPI, Pydantic ve SQLite (SQLAlchemy) ile geliştirilmiş bir URL kısaltma servisi."
)

# Uygulama başladığında veritabanı tablolarını oluştur.
create_db_tables()


# --- Veri Modelleme (Pydantic) ---
# Kullanıcının göndereceği istek gövdesini tanımlar.
class URLCreate(BaseModel):
    long_url: str


# --- Veritabanı Bağımlılığı ---
# Her istek için bir veritabanı oturumu oluşturur ve işi bitince kapatır.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- Yardımcı Fonksiyonlar ---
def generate_short_code(length=6):
    """Rastgele alfanümerik kısa kod üretir."""
    characters = string.ascii_letters + string.digits  # A-Z, a-z, 0-9
    return ''.join(random.choice(characters) for _ in range(length))


# --- API End-point'leri ---

@app.get("/", tags=["Kök"])
def read_root():
    """API'nin durumu ve dokümantasyon linki."""
    return {"message": "URL Kısaltıcı API çalışıyor ve veriler kalıcıdır!",
            "docs": "/docs"}


@app.post("/shorten", tags=["URL İşlemleri"])
def create_short_url(url: URLCreate, request: Request, db: Session = Depends(get_db)):
    """Uzun URL'yi alır, kısa bir kod oluşturur ve veritabanına kaydeder."""

    # Yeni bir kısa kod üret
    short_code = generate_short_code()

    # --- SQLALCHEMY İŞLEMİ ---
    # Yeni URL objesi oluştur
    db_url = URL(short_code=short_code, long_url=url.long_url)

    # Veritabanına ekle, kaydet ve objeyi yenile
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    # --- SONUÇ ---

    # Kısa URL'yi oluştur (Örn: http://127.0.0.1:8080/r/short_code)
    base_url = str(request.base_url)
    short_url = f"{base_url}r/{short_code}"

    return {
        "long_url": url.long_url,
        "short_code": short_code,
        "short_url": short_url
    }


@app.get("/r/{short_code}", tags=["URL İşlemleri"])
def redirect_to_long_url(short_code: str, db: Session = Depends(get_db)):
    """Kısa kod ile eşleşen orijinal URL'ye yönlendirir."""

    # --- SQLALCHEMY İŞLEMİ ---
    # Veritabanında kodu ara
    db_url = db.query(URL).filter(URL.short_code == short_code).first()
    # --- SONUÇ ---

    if db_url:
        long_url = db_url.long_url

        # HTTP 307 (Temporary Redirect) ile yönlendir
        return RedirectResponse(url=long_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
    else:
        # Eğer kod bulunamazsa hata döndür
        raise HTTPException(
            status_code=404,
            detail="Bu kısa kod bulunamadı veya süresi dolmuş olabilir."
        )