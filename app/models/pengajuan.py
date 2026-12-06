
from app.extensions import db


class Pengajuan(db.Model):
    __tablename__ = 'pengajuan'

    id_pengajuan = db.Column(
        db.Integer,
        primary_key=True
    )

    id_user = db.Column(
        db.Integer,
        db.ForeignKey('users.id_user'),
        nullable=False
    )

    id_sim = db.Column(
        db.Integer,
        db.ForeignKey('sim.id_sim')
    )

    id_kendaraan = db.Column(
        db.Integer,
        db.ForeignKey('kendaraan.id_kendaraan')
    )

    jenis_layanan = db.Column(
        db.String(50),
        nullable=False
    )

    tanggal_pengajuan = db.Column(
        db.Date,
        nullable=False
    )

    status_pengajuan = db.Column(
        db.String(20),
        default='Draf'
    )

    # Relasi ke data tes
    tes = db.relationship(
        'Tes',
        backref='pengajuan',
        lazy=True,
        cascade='all, delete-orphan'
    )

    # Relasi ke data pembayaran
    pembayaran = db.relationship(
        'Pembayaran',
        backref='pengajuan',
        lazy=True,
        cascade='all, delete-orphan'
    )

    # Relasi ke data pengiriman
    pengiriman = db.relationship(
        'Pengiriman',
        backref='pengajuan',
        lazy=True,
        cascade='all, delete-orphan'
    )
