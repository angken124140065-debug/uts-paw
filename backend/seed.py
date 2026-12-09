import json
from pathlib import Path
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import engine
from models import Kategori, Destinasi

kategori_awal = [
    "Pantai",
    "Bukit",
    "Taman Wisata",
    "Danau",
    "Air Terjun"
]

with Session(engine) as db:
    for nama in kategori_awal:
        ada = db.scalar(
            select(Kategori).where(Kategori.nama == nama)
        )
        if ada is None:
            db.add(Kategori(nama=nama))

    db.commit()

    lokasi = Path("../app/public/data/koleksi.json")
    data = json.loads(lokasi.read_text())

    for item in data:
        ada = db.scalar(
            select(Destinasi).where(
                Destinasi.judul == item["judul"]
            )
        )

        if ada is None:
            kategori = db.scalar(
                select(Kategori).where(
                    Kategori.nama == item["kategori"]
                )
            )

            db.add(Destinasi(
                judul=item["judul"],
                kategori_id=kategori.id,
                kabupaten=item["kabupaten"],
                harga_tiket=int(item["hargaTiket"]),
                jam_buka=item["jamBuka"]
            ))

    db.commit()
    print("Data destinasi berhasil disimpan ke PostgreSQL!")
