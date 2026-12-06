from app.extensions import db

class Pembayaran(db.Model):
    __tablename__ = 'pembayaran'

    id_pembayaran = db.Column(db.Integer, primary_key=True)
    id_pengajuan = db.Column(db.Integer, db.ForeignKey('pengajuan.id_pengajuan'), unique=True, nullable=False)
    kode_bayar = db.Column(db.String(50), unique=True, nullable=False)
    jumlah_bayar = db.Column(db.Numeric(12, 2), nullable=False)
    metode_pembayaran = db.Column(db.String(30))
    status_pembayaran = db.Column(db.String(20), default='Pending')
    tanggal_bayar = db.Column(db.DateTime)