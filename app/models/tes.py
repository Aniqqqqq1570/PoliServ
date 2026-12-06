from app.extensions import db

class Tes(db.Model):
    __tablename__ = 'tes'

    id_tes = db.Column(db.Integer, primary_key=True)
    id_pengajuan = db.Column(db.Integer, db.ForeignKey('pengajuan.id_pengajuan'), nullable=False)
    jenis_tes = db.Column(db.String(20), nullable=False)
    hasil_tes = db.Column(db.String(20))
    tanggal_tes = db.Column(db.Date)