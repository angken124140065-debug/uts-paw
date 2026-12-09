from sqlalchemy import Integer, String, ForeignKey, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

class Destinasi(Base):
    __tablename__ = "destinasi"
    __table_args__ = (
        CheckConstraint("harga_tiket >= 0", name="cek_harga"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    judul: Mapped[str] = mapped_column(String(200), nullable=False)
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategori.id"), nullable=False
    )
    kabupaten: Mapped[str] = mapped_column(String(100), nullable=False)
    harga_tiket: Mapped[int] = mapped_column(Integer, nullable=False)
    jam_buka: Mapped[str] = mapped_column(String(50), nullable=False)

    kategori: Mapped[Kategori] = relationship()
