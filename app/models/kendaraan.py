from app.extensions import db

class Kendaraan(db.Model):
    __tablename__ = 'kendaraan'

    id_kendaraan = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('users.id_user'), nullable=False)
    no_polisi = db.Column(db.String(15), unique=True, nullable=False)
    no_rangka = db.Column(db.String(50), unique=True, nullable=False)
    no_mesin = db.Column(db.String(50), unique=True, nullable=False)
    merk_tipe = db.Column(db.String(100))
    tahun_pembuatan = db.Column(db.Integer)
    warna = db.Column(db.String(30))