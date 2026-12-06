
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.utils.decorators import role_required

from app.models.user import User
from app.models.pengajuan import Pengajuan
from app.models.pembayaran import Pembayaran
from app.models.pengiriman import Pengiriman


admin_bp = Blueprint(
    'admin',
    __name__,
    url_prefix='/admin'
)


# DASHBOARD ADMIN

@admin_bp.route('/dashboard')
@role_required('admin')
def dashboard():

    total_masyarakat = User.query.filter_by(
        role='masyarakat'
    ).count()

    total_petugas = User.query.filter_by(
        role='petugas'
    ).count()

    total_verifikasi = User.query.filter_by(
        role='masyarakat',
        status_verifikasi='Belum Diverifikasi'
    ).count()

    total_pengajuan = Pengajuan.query.count()

    pengajuan_draf = Pengajuan.query.filter_by(
        status_pengajuan='Draf'
    ).count()

    pengajuan_diproses = Pengajuan.query.filter_by(
        status_pengajuan='Diproses'
    ).count()

    pengajuan_selesai = Pengajuan.query.filter_by(
        status_pengajuan='Selesai'
    ).count()

    total_pembayaran = Pembayaran.query.count()

    pembayaran_pending = Pembayaran.query.filter_by(
        status_pembayaran='Pending'
    ).count()

    pembayaran_lunas = Pembayaran.query.filter_by(
        status_pembayaran='Lunas'
    ).count()

    total_pengiriman = Pengiriman.query.count()

    data_pengajuan = Pengajuan.query.order_by(
        Pengajuan.id_pengajuan.desc()
    ).limit(5).all()

    data_pembayaran = Pembayaran.query.order_by(
        Pembayaran.id_pembayaran.desc()
    ).limit(5).all()

    data_pengiriman = Pengiriman.query.order_by(
        Pengiriman.id_pengiriman.desc()
    ).limit(5).all()

    return render_template(
        'admin/dashboard.html',
        halaman='dashboard',

        total_masyarakat=total_masyarakat,
        total_petugas=total_petugas,
        total_verifikasi=total_verifikasi,

        total_pengajuan=total_pengajuan,
        pengajuan_draf=pengajuan_draf,
        pengajuan_diproses=pengajuan_diproses,
        pengajuan_selesai=pengajuan_selesai,

        total_pembayaran=total_pembayaran,
        pembayaran_pending=pembayaran_pending,
        pembayaran_lunas=pembayaran_lunas,

        total_pengiriman=total_pengiriman,

        data_pengajuan=data_pengajuan,
        data_pembayaran=data_pembayaran,
        data_pengiriman=data_pengiriman
    )


# KELOLA DATA USER

@admin_bp.route('/users')
@role_required('admin')
def users():

    data_user = User.query.order_by(
        User.id_user.desc()
    ).all()

    return render_template(
        'admin/users.html',
        data_user=data_user
    )


# TAMBAH AKUN PETUGAS

@admin_bp.route('/users/tambah-petugas', methods=['POST'])
@role_required('admin')
def tambah_petugas():

    nik = request.form.get('nik', '').strip()
    nama_lengkap = request.form.get('nama_lengkap', '').strip()
    no_hp = request.form.get('no_hp', '').strip()
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')

    if not all([nik, nama_lengkap, no_hp, email, password]):
        flash('Semua data petugas wajib diisi.', 'danger')
        return redirect(url_for('admin.users'))

    if len(nik) != 16 or not nik.isdigit():
        flash('NIK harus terdiri dari 16 angka.', 'danger')
        return redirect(url_for('admin.users'))

    if not no_hp.isdigit() or not 10 <= len(no_hp) <= 15:
        flash('Nomor HP harus terdiri dari 10 sampai 15 angka.', 'danger')
        return redirect(url_for('admin.users'))

    if len(nama_lengkap) > 100:
        flash('Nama lengkap maksimal 100 karakter.', 'danger')
        return redirect(url_for('admin.users'))

    if len(email) > 100 or '@' not in email or '.' not in email.split('@')[-1]:
        flash('Format email tidak valid.', 'danger')
        return redirect(url_for('admin.users'))

    if len(password) < 8:
        flash('Password minimal 8 karakter.', 'danger')
        return redirect(url_for('admin.users'))

    if User.query.filter_by(nik=nik).first():
        flash('NIK sudah terdaftar.', 'danger')
        return redirect(url_for('admin.users'))

    if User.query.filter_by(email=email).first():
        flash('Email sudah digunakan.', 'danger')
        return redirect(url_for('admin.users'))

    try:
        petugas = User(
            nik=nik,
            nama_lengkap=nama_lengkap,
            no_hp=no_hp,
            email=email,
            password=generate_password_hash(password),
            status_verifikasi='Terverifikasi',
            role='petugas'
        )

        db.session.add(petugas)
        db.session.commit()

        flash('Akun petugas berhasil ditambahkan.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal menambahkan akun petugas.', 'danger')

    return redirect(url_for('admin.users'))


# UBAH ROLE USER

@admin_bp.route('/users/<int:id_user>/role', methods=['POST'])
@role_required('admin')
def update_role(id_user):

    data = User.query.get_or_404(id_user)

    role = request.form.get('role', '').strip()

    # Admin hanya dapat mengatur role masyarakat dan petugas
    if role not in ['masyarakat', 'petugas']:
        flash('Role yang dipilih tidak valid.', 'danger')
        return redirect(url_for('admin.users'))

    if data.id_user == current_user.id_user:
        flash('Role akun yang sedang digunakan tidak dapat diubah.', 'danger')
        return redirect(url_for('admin.users'))

    if data.role == 'admin':
        flash('Role akun admin tidak dapat diubah.', 'danger')
        return redirect(url_for('admin.users'))

    # Masyarakat yang memiliki data layanan tidak boleh dialihkan menjadi petugas
    if data.role == 'masyarakat' and role == 'petugas':

        if data.pengajuans or data.sims or data.kendaraans:
            flash(
                'Role tidak dapat diubah karena pengguna sudah memiliki data layanan.',
                'danger'
            )
            return redirect(url_for('admin.users'))

    try:
        data.role = role

        # Jika diubah menjadi petugas, status verifikasi langsung aktif
        if role == 'petugas':
            data.status_verifikasi = 'Terverifikasi'

        db.session.commit()

        flash('Role pengguna berhasil diperbarui.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal memperbarui role pengguna.', 'danger')

    return redirect(url_for('admin.users'))


# HAPUS USER

@admin_bp.route('/users/<int:id_user>/hapus', methods=['POST'])
@role_required('admin')
def hapus_user(id_user):

    data = User.query.get_or_404(id_user)

    if data.id_user == current_user.id_user:
        flash('Akun yang sedang digunakan tidak dapat dihapus.', 'danger')
        return redirect(url_for('admin.users'))

    if data.role == 'admin':
        flash('Akun admin tidak dapat dihapus melalui halaman ini.', 'danger')
        return redirect(url_for('admin.users'))

    if data.pengajuans:
        flash(
            'Pengguna tidak dapat dihapus karena memiliki riwayat pengajuan.',
            'danger'
        )
        return redirect(url_for('admin.users'))

    if data.sims or data.kendaraans:
        flash(
            'Pengguna tidak dapat dihapus karena masih memiliki data SIM atau kendaraan.',
            'danger'
        )
        return redirect(url_for('admin.users'))

    try:
        db.session.delete(data)
        db.session.commit()

        flash('Pengguna berhasil dihapus.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal menghapus pengguna.', 'danger')

    return redirect(url_for('admin.users'))


# MONITORING PENGAJUAN

@admin_bp.route('/pengajuan')
@role_required('admin')
def pengajuan():

    data_pengajuan = Pengajuan.query.order_by(
        Pengajuan.id_pengajuan.desc()
    ).all()

    return render_template(
        'admin/dashboard.html',
        halaman='pengajuan',
        data_pengajuan=data_pengajuan
    )


# MONITORING PEMBAYARAN

@admin_bp.route('/pembayaran')
@role_required('admin')
def pembayaran():

    data_pembayaran = Pembayaran.query.order_by(
        Pembayaran.id_pembayaran.desc()
    ).all()

    return render_template(
        'admin/dashboard.html',
        halaman='pembayaran',
        data_pembayaran=data_pembayaran
    )


# MONITORING PENGIRIMAN

@admin_bp.route('/pengiriman')
@role_required('admin')
def pengiriman():

    data_pengiriman = Pengiriman.query.order_by(
        Pengiriman.id_pengiriman.desc()
    ).all()

    return render_template(
        'admin/dashboard.html',
        halaman='pengiriman',
        data_pengiriman=data_pengiriman
    )
