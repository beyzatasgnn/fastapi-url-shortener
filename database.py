from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# Veritabanı dosyamızın adı. Proje klasöründe oluşacaktır.
SQLALCHEMY_DATABASE_URL = "sqlite:///./shortener.db"

# Veritabanı motoru oluşturuluyor (check_same_thread=False SQLite için gereklidir)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Her bir veritabanı oturumu (session) için SessionLocal nesnesi
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Veritabanı modelleri için temel sınıf
Base = declarative_base()


# --- Veri Modeli (Tablo Yapısı) ---
class URL(Base):
    __tablename__ = "urls"  # Tablo adı

    id = Column(Integer, primary_key=True, index=True)
    short_code = Column(String, unique=True, index=True)
    long_url = Column(String, index=True)


# Veritabanı tablolarını oluşturma (Dosya yoksa veya tablolar eksikse)
def create_db_tables():
    Base.metadata.create_all(bind=engine)