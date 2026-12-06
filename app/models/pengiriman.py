from app.extensions import db

class Pengiriman(db.Model):
    __tablename__ = 'pengiriman'

    id_pengiriman = db.Column(db.Integer, primary_key=True)
    id_pengajuan = db.Column(db.Integer, db.ForeignKey('pengajuan.id_pengajuan'), unique=True, nullable=False)
    no_resi = db.Column(db.String(50), unique=True)
    kurir = db.Column(db.String(50))
    alamat_tujuan = db.Column(db.Text, nullable=False)
    status_pengiriman = db.Column(db.String(30), default='Belum Dikirim')