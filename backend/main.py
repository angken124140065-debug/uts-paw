from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import get_db
from models import Kategori, Destinasi

app = FastAPI(title="API Destinasi Wisata Lampung")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):[0-9]+",
    allow_methods=["*"],
    allow_headers=["*"]
)

class ItemIn(BaseModel):
    judul: str = Field(min_length=3, max_length=200)
    kategori: str = Field(min_length=1, max_length=100)
    kabupaten: str = Field(min_length=1, max_length=100)
    hargaTiket: int = Field(ge=0, le=2147483647)
    jamBuka: str = Field(min_length=1, max_length=50)

class ItemOut(ItemIn):
    id: str

def format_item(item):
    return {
        "id": str(item.id),
        "judul": item.judul,
        "kategori": item.kategori.nama,
        "kabupaten": item.kabupaten,
        "hargaTiket": item.harga_tiket,
        "jamBuka": item.jam_buka
    }

def cari_item(id, db):
    item = db.get(Destinasi, id)
    if item is None:
        raise HTTPException(404, "Destinasi tidak ditemukan")
    return item

def cari_kategori(nama, db):
    kategori = db.scalar(
        select(Kategori).where(Kategori.nama == nama)
    )
    if kategori is None:
        raise HTTPException(422, "Kategori tidak tersedia")
    return kategori

@app.get("/kategori")
def get_kategori(db: Session = Depends(get_db)):
    return db.scalars(select(Kategori).order_by(Kategori.id)).all()

@app.get("/item", response_model=list[ItemOut])
def get_item(db: Session = Depends(get_db)):
    data = db.scalars(
        select(Destinasi).order_by(Destinasi.id)
    ).all()
    return [format_item(item) for item in data]

@app.get("/item/{id}", response_model=ItemOut)
def detail_item(id: int, db: Session = Depends(get_db)):
    return format_item(cari_item(id, db))

@app.post("/item", status_code=201, response_model=ItemOut)
def tambah_item(data: ItemIn, db: Session = Depends(get_db)):
    kategori = cari_kategori(data.kategori, db)

    item = Destinasi(
        judul=data.judul,
        kategori_id=kategori.id,
        kabupaten=data.kabupaten,
        harga_tiket=data.hargaTiket,
        jam_buka=data.jamBuka
    )

    db.add(item)
    db.commit()
    db.refresh(item)
    return format_item(item)

@app.put("/item/{id}", response_model=ItemOut)
def ubah_item(id: int, data: ItemIn, db: Session = Depends(get_db)):
    item = cari_item(id, db)
    kategori = cari_kategori(data.kategori, db)

    item.judul = data.judul
    item.kategori_id = kategori.id
    item.kabupaten = data.kabupaten
    item.harga_tiket = data.hargaTiket
    item.jam_buka = data.jamBuka

    db.commit()
    db.refresh(item)
    return format_item(item)

@app.delete("/item/{id}", status_code=204)
def hapus_item(id: int, db: Session = Depends(get_db)):
    item = cari_item(id, db)
    db.delete(item)
    db.commit()
    return Response(status_code=204)
