
from app.extensions import db, login_manager
from flask_login import UserMixin


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id_user = db.Column(db.Integer, primary_key=True)
    nik = db.Column(db.String(16), unique=True, nullable=False)
    nama_lengkap = db.Column(db.String(100), nullable=False)
    no_hp = db.Column(db.String(15), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    foto_ktp = db.Column(db.String(255))
    foto_selfie = db.Column(db.String(255))
    status_verifikasi = db.Column(
        db.String(20),
        default='Belum Diverifikasi'
    )
    role = db.Column(db.String(20), default='masyarakat')

    sims = db.relationship(
        'SIM',
        backref='pemilik',
        lazy=True
    )

    kendaraans = db.relationship(
        'Kendaraan',
        backref='pemilik',
        lazy=True
    )

    pengajuans = db.relationship(
        'Pengajuan',
        backref='pemohon',
        lazy=True
    )

    def get_id(self):
        return str(self.id_user)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
