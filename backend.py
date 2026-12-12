from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
import hashlib

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SIRI_YETU = "Mfumo_Wakala_Siri_2024" 

DATABASE_URL = "sqlite:///./miamala.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Function ya kusimba nywila
def simba_nywila(nywila):
    return hashlib.sha256(nywila.encode()).hexdigest()

# Jedwali la Miamala
class MuamalaDB(Base):
    __tablename__ = "miamala"
    id = Column(Integer, primary_key=True, index=True)
    muda = Column(DateTime, default=datetime.datetime.now)
    mtandao = Column(String)
    kiasi = Column(Float)
    aina = Column(String)

# JEDWALI JIPYA LA WATUMIAJI
class MtumiajiDB(Base):
    __tablename__ = "watumiaji"
    id = Column(Integer, primary_key=True, index=True)
    jina = Column(String, unique=True, index=True)
    nywila = Column(String)
    wadhifa = Column(String) # Mfano: "admin" au "mfanyakazi"

Base.metadata.create_all(bind=engine)

# Muundo wa taarifa

# ====== CODE YA KUTENGENEZA ADMIN MTANDAONI ======
def tengeneza_admin_wa_mwanzo():
    db = SessionLocal()
    try:
        # Angalia kama admin yupo
        admin = db.query(MtumiajiDB).filter(MtumiajiDB.jina == "admin").first()
        if not admin:
            # Kama hayupo, mtengeze
            nywila_imefichwa = simba_nywila("1234")
            mtumiaji_mpya = MtumiajiDB(jina="admin", nywila=nywila_imefichwa, wadhifa="Admin")
            db.add(mtumiaji_mpya)
            db.commit()
            print("Mtumiaji admin ameundwa kikamilifu mtandaoni!")
    except Exception as e:
        print(f"Kosa: {e}")
    finally:
        db.close()

# Washa kazi hii mfumo unapowaka
tengeneza_admin_wa_mwanzo()
# =================================================
class Muamala(BaseModel):
    mtandao: str
    kiasi: float
    aina: str

class Mtumiaji(BaseModel):
    jina: str
    nywila: str
    wadhifa: str

@app.post("/pokea-muamala")
async def pokea_muamala(muamala: Muamala, x_api_key: str = Header(None)):
    if x_api_key != SIRI_YETU:
        raise HTTPException(status_code=401, detail="Huna ruhusa!")
    db = SessionLocal()
    try:
        muamala_mpya = MuamalaDB(mtandao=muamala.mtandao, kiasi=muamala.kiasi, aina=muamala.aina)
        db.add(muamala_mpya)
        db.commit()
        return {"ujumbe": "Imepokelewa!"}
    finally:
        db.close()

@app.get("/miamala")
async def pata_miamala():
    db = SessionLocal()
    try:
        miamala_yote = db.query(MuamalaDB).order_by(MuamalaDB.id.desc()).all()
        return [{"muda": m.muda.strftime("%Y-%m-%d %H:%M:%S"), "mtandao": m.mtandao, "kiasi": m.kiasi, "aina": m.aina} for m in miamala_yote]
    finally:
        db.close()

# API YA KUONGEZA MTUMIAJI MPYA
@app.post("/ongeza-mtumiaji")
async def ongeza_mtumiaji(mtumiaji: Mtumiaji, x_api_key: str = Header(None)):
    if x_api_key != SIRI_YETU:
        raise HTTPException(status_code=401, detail="Huna ruhusa ya kuongeza mtumiaji!")
    db = SessionLocal()
    try:
        # Hakikisha jina halijatumika
        kama_yupo = db.query(MtumiajiDB).filter(MtumiajiDB.jina == mtumiaji.jina).first()
        if kama_yupo:
            raise HTTPException(status_code=400, detail="Jina hili limeshatumika!")
        
        mtumiaji_mpya = MtumiajiDB(
            jina=mtumiaji.jina,
            nywila=simba_nywila(mtumiaji.nywila),
            wadhifa=mtumiaji.wadhifa
        )
        db.add(mtumiaji_mpya)
        db.commit()
        return {"ujumbe": "Mtumiaji ameongezwa kikamilifu!"}
    finally:
        db.close()

# API YA KUHAKIKI MTUMIAJI (LOGIN)
@app.post("/ingia")
async def ingia(mtumiaji: Mtumiaji):
    db = SessionLocal()
    try:
        mtumiaji_aliyepo = db.query(MtumiajiDB).filter(MtumiajiDB.jina == mtumiaji.jina).first()
        if not mtumiaji_aliyepo:
            raise HTTPException(status_code=401, detail="Jina au nywila si sahihi!")
        
        if mtumiaji_aliyepo.nywila != simba_nywila(mtumiaji.nywila):
            raise HTTPException(status_code=401, detail="Jina au nywila si sahihi!")
            
        return {"jina": mtumiaji_aliyepo.jina, "wadhifa": mtumiaji_aliyepo.wadhifa}
    finally:
        db.close()
