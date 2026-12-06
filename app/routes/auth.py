
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db
from app.models.user import User


auth = Blueprint(
    'auth',
    __name__,
    url_prefix='/auth'
)


# REDIRECT DASHBOARD

def redirect_dashboard(user):

    if user.role == 'masyarakat':
        return redirect(url_for('masyarakat.dashboard'))

    elif user.role == 'petugas':
        return redirect(url_for('petugas.dashboard'))

    elif user.role == 'admin':
        return redirect(url_for('admin.dashboard'))

    return redirect(url_for('auth.login'))


# REGISTER

@auth.route('/register', methods=['GET', 'POST'])
def register():

    if current_user.is_authenticated:
        return redirect_dashboard(current_user)

    if request.method == 'POST':

        nik = request.form.get('nik', '').strip()
        nama_lengkap = request.form.get('nama_lengkap', '').strip()
        no_hp = request.form.get('no_hp', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        konfirmasi_password = request.form.get('konfirmasi_password', '')

        if not all([nik, nama_lengkap, no_hp, email, password, konfirmasi_password]):
            flash('Semua kolom wajib diisi.', 'danger')
            return redirect(url_for('auth.register'))

        if len(nik) != 16 or not nik.isdigit():
            flash('NIK harus terdiri dari 16 angka.', 'danger')
            return redirect(url_for('auth.register'))

        if len(nama_lengkap) > 100:
            flash('Nama maksimal 100 karakter.', 'danger')
            return redirect(url_for('auth.register'))

        if not no_hp.isdigit() or not 10 <= len(no_hp) <= 15:
            flash('Nomor HP harus terdiri dari 10 sampai 15 angka.', 'danger')
            return redirect(url_for('auth.register'))

        if len(email) > 100 or '@' not in email or '.' not in email.split('@')[-1]:
            flash('Format email tidak valid.', 'danger')
            return redirect(url_for('auth.register'))

        if len(password) < 8:
            flash('Password minimal 8 karakter.', 'danger')
            return redirect(url_for('auth.register'))

        if password != konfirmasi_password:
            flash('Konfirmasi password tidak cocok.', 'danger')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(nik=nik).first():
            flash('NIK sudah terdaftar.', 'danger')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(email=email).first():
            flash('Email sudah digunakan.', 'danger')
            return redirect(url_for('auth.register'))

        try:
            user = User(
                nik=nik,
                nama_lengkap=nama_lengkap,
                no_hp=no_hp,
                email=email,
                password=generate_password_hash(password),
                status_verifikasi='Belum Diverifikasi',
                role='masyarakat'
            )

            db.session.add(user)
            db.session.commit()

            flash('Pendaftaran berhasil. Silakan login menggunakan akun Anda.', 'success')
            return redirect(url_for('auth.login'))

        except Exception as e:
            db.session.rollback()
            print("REGISTER ERROR:", e)
            flash('Pendaftaran gagal. Silakan coba kembali.', 'danger')

    return render_template('auth/register.html')


# LOGIN

@auth.route('/login', methods=['GET', 'POST'])
def login():

    if current_user.is_authenticated:
        return redirect_dashboard(current_user)

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        print("\n========== LOGIN DEBUG ==========")
        print("EMAIL INPUT:", repr(email))

        if not email or not password:
            flash('Email dan password wajib diisi.', 'danger')
            return redirect(url_for('auth.login'))

        try:
            user = User.query.filter_by(email=email).first()

            print("USER DITEMUKAN:", user is not None)

            if user:
                print("EMAIL DATABASE:", repr(user.email))
                print("ROLE:", user.role)

                password_cocok = check_password_hash(user.password, password)
                print("PASSWORD COCOK:", password_cocok)

                if password_cocok:

                    if user.role not in ['masyarakat', 'petugas', 'admin']:
                        flash('Role akun tidak valid. Hubungi administrator.', 'danger')
                        return redirect(url_for('auth.login'))

                    login_user(user)

                    print("LOGIN BERHASIL")
                    print("=================================\n")

                    flash('Login berhasil. Selamat datang di PoliServ.', 'success')
                    return redirect_dashboard(user)

            print("LOGIN GAGAL")
            print("=================================\n")

            flash('Email atau password salah.', 'danger')
            return redirect(url_for('auth.login'))

        except Exception as e:
            db.session.rollback()
            print("LOGIN ERROR:", repr(e))
            flash('Terjadi kesalahan saat login.', 'danger')
            return redirect(url_for('auth.login'))

    return render_template('auth/login.html')


# LOGOUT

@auth.route('/logout', methods=['POST'])
def logout():

    if current_user.is_authenticated:
        logout_user()

    flash('Anda berhasil keluar dari akun.', 'success')
    return redirect(url_for('auth.login'))
