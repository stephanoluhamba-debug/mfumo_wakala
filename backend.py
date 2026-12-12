from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker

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

class MuamalaDB(Base):
    __tablename__ = "miamala"
    id = Column(Integer, primary_key=True, index=True)
    muda = Column(DateTime, default=datetime.datetime.now)
    mtandao = Column(String)
    kiasi = Column(Float)
    aina = Column(String)

Base.metadata.create_all(bind=engine)

class Muamala(BaseModel):
    mtandao: str
    kiasi: float
    aina: str

@app.post("/pokea-muamala")
async def pokea_muamala(muamala: Muamala, x_api_key: str = Header(None)):
    if x_api_key != SIRI_YETU:
        raise HTTPException(status_code=401, detail="Huna ruhusa! API Key si sahihi.")
    
    db = SessionLocal()
    try:
        muamala_mpya = MuamalaDB(
            mtandao=muamala.mtandao,
            kiasi=muamala.kiasi,
            aina=muamala.aina
        )
        db.add(muamala_mpya)
        db.commit()
        db.refresh(muamala_mpya)
        return {"ujumbe": "Imepokelewa na kuhifadhiwa!", "taarifa": muamala_mpya}
    finally:
        db.close()

# MLANGO MPYA WA KUSOMA TAARIFA KWA AJILI YA DASHIBODI
@app.get("/miamala")
async def pata_miamala():
    db = SessionLocal()
    try:
        miamala_yote = db.query(MuamalaDB).order_by(MuamalaDB.id.desc()).all()
        matokeo = []
        for m in miamala_yote:
            matokeo.append({
                "muda": m.muda.strftime("%Y-%m-%d %H:%M:%S"),
                "mtandao": m.mtandao,
                "kiasi": m.kiasi,
                "aina": m.aina
            })
        return matokeo
    finally:
        db.close()