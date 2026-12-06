from app.extensions import db

class SIM(db.Model):
    __tablename__ = 'sim'

    id_sim = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('users.id_user'), nullable=False)
    nomor_sim = db.Column(db.String(30), unique=True, nullable=False)
    jenis_sim = db.Column(db.String(10), nullable=False)
    tanggal_terbit = db.Column(db.Date)
    masa_berlaku = db.Column(db.Date, nullable=False)
    golongan_sim = db.Column(db.String(20))