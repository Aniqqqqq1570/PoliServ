
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from datetime import date
from uuid import uuid4

from app.extensions import db
from app.utils.decorators import role_required

from app.models.sim import SIM
from app.models.kendaraan import Kendaraan
from app.models.pengajuan import Pengajuan
from app.models.pembayaran import Pembayaran


masyarakat_bp = Blueprint(
    'masyarakat',
    __name__,
    url_prefix='/masyarakat'
)


TARIF_SIM = 150000
TARIF_STNK = 100000


# DASHBOARD

@masyarakat_bp.route('/dashboard')
@role_required('masyarakat')
def dashboard():

    total_sim = SIM.query.filter_by(
        id_user=current_user.id_user
    ).count()

    total_kendaraan = Kendaraan.query.filter_by(
        id_user=current_user.id_user
    ).count()

    total_pengajuan = Pengajuan.query.filter_by(
        id_user=current_user.id_user
    ).count()

    pengajuan_terbaru = Pengajuan.query.filter_by(
        id_user=current_user.id_user
    ).order_by(
        Pengajuan.id_pengajuan.desc()
    ).limit(5).all()

    return render_template(
        'masyarakat/dashboard.html',
        total_sim=total_sim,
        total_kendaraan=total_kendaraan,
        total_pengajuan=total_pengajuan,
        pengajuan_terbaru=pengajuan_terbaru
    )


# DATA SIM

@masyarakat_bp.route('/sim')
@role_required('masyarakat')
def sim():

    data_sim = SIM.query.filter_by(
        id_user=current_user.id_user
    ).order_by(
        SIM.id_sim.desc()
    ).all()

    return render_template(
        'masyarakat/sim.html',
        data_sim=data_sim
    )


@masyarakat_bp.route('/sim/tambah', methods=['POST'])
@role_required('masyarakat')
def tambah_sim():

    nomor_sim = request.form.get('nomor_sim', '').strip()
    jenis_sim = request.form.get('jenis_sim', '').strip()
    tanggal_terbit = request.form.get('tanggal_terbit', '').strip()
    masa_berlaku = request.form.get('masa_berlaku', '').strip()
    golongan_sim = request.form.get('golongan_sim', '').strip()

    if not all([nomor_sim, jenis_sim, masa_berlaku]):
        flash('Nomor SIM, jenis SIM, dan masa berlaku wajib diisi.', 'danger')
        return redirect(url_for('masyarakat.sim'))

    if jenis_sim not in ['A', 'C', 'BI', 'BII', 'D', 'DI']:
        flash('Jenis SIM tidak valid.', 'danger')
        return redirect(url_for('masyarakat.sim'))

    if SIM.query.filter_by(nomor_sim=nomor_sim).first():
        flash('Nomor SIM sudah terdaftar.', 'danger')
        return redirect(url_for('masyarakat.sim'))

    try:
        tanggal_terbit_value = (
            date.fromisoformat(tanggal_terbit)
            if tanggal_terbit else None
        )

        masa_berlaku_value = date.fromisoformat(masa_berlaku)

        if tanggal_terbit_value and tanggal_terbit_value > masa_berlaku_value:
            flash('Tanggal terbit tidak boleh melebihi masa berlaku.', 'danger')
            return redirect(url_for('masyarakat.sim'))

        if masa_berlaku_value < date.today():
            flash('Masa berlaku SIM tidak boleh menggunakan tanggal yang sudah lewat.', 'danger')
            return redirect(url_for('masyarakat.sim'))

        data = SIM(
            id_user=current_user.id_user,
            nomor_sim=nomor_sim,
            jenis_sim=jenis_sim,
            tanggal_terbit=tanggal_terbit_value,
            masa_berlaku=masa_berlaku_value,
            golongan_sim=golongan_sim
        )

        db.session.add(data)
        db.session.commit()

        flash('Data SIM berhasil ditambahkan.', 'success')

    except ValueError:
        db.session.rollback()
        flash('Format tanggal tidak valid.', 'danger')

    except Exception:
        db.session.rollback()
        flash('Gagal menambahkan data SIM.', 'danger')

    return redirect(url_for('masyarakat.sim'))


@masyarakat_bp.route('/sim/<int:id_sim>/hapus', methods=['POST'])
@role_required('masyarakat')
def hapus_sim(id_sim):

    data = SIM.query.filter_by(
        id_sim=id_sim,
        id_user=current_user.id_user
    ).first_or_404()

    pengajuan = Pengajuan.query.filter_by(
        id_sim=id_sim,
        id_user=current_user.id_user
    ).first()

    if pengajuan:
        flash(
            'SIM tidak dapat dihapus karena sudah digunakan dalam pengajuan.',
            'danger'
        )
        return redirect(url_for('masyarakat.sim'))

    try:
        db.session.delete(data)
        db.session.commit()

        flash('Data SIM berhasil dihapus.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal menghapus data SIM.', 'danger')

    return redirect(url_for('masyarakat.sim'))


# DATA KENDARAAN

@masyarakat_bp.route('/kendaraan')
@role_required('masyarakat')
def kendaraan():

    data_kendaraan = Kendaraan.query.filter_by(
        id_user=current_user.id_user
    ).order_by(
        Kendaraan.id_kendaraan.desc()
    ).all()

    return render_template(
        'masyarakat/kendaraan.html',
        data_kendaraan=data_kendaraan
    )


@masyarakat_bp.route('/kendaraan/tambah', methods=['POST'])
@role_required('masyarakat')
def tambah_kendaraan():

    no_polisi = request.form.get('no_polisi', '').strip().upper()
    no_rangka = request.form.get('no_rangka', '').strip()
    no_mesin = request.form.get('no_mesin', '').strip()
    merk_tipe = request.form.get('merk_tipe', '').strip()
    tahun_pembuatan = request.form.get('tahun_pembuatan', '').strip()
    warna = request.form.get('warna', '').strip()

    if not all([no_polisi, no_rangka, no_mesin]):
        flash(
            'Nomor polisi, nomor rangka, dan nomor mesin wajib diisi.',
            'danger'
        )
        return redirect(url_for('masyarakat.kendaraan'))

    if Kendaraan.query.filter_by(no_polisi=no_polisi).first():
        flash('Nomor polisi sudah terdaftar.', 'danger')
        return redirect(url_for('masyarakat.kendaraan'))

    if Kendaraan.query.filter_by(no_rangka=no_rangka).first():
        flash('Nomor rangka sudah terdaftar.', 'danger')
        return redirect(url_for('masyarakat.kendaraan'))

    if Kendaraan.query.filter_by(no_mesin=no_mesin).first():
        flash('Nomor mesin sudah terdaftar.', 'danger')
        return redirect(url_for('masyarakat.kendaraan'))

    try:
        tahun_value = int(tahun_pembuatan) if tahun_pembuatan else None

        if tahun_value and (
            tahun_value < 1900 or tahun_value > date.today().year
        ):
            flash('Tahun pembuatan tidak valid.', 'danger')
            return redirect(url_for('masyarakat.kendaraan'))

        data = Kendaraan(
            id_user=current_user.id_user,
            no_polisi=no_polisi,
            no_rangka=no_rangka,
            no_mesin=no_mesin,
            merk_tipe=merk_tipe,
            tahun_pembuatan=tahun_value,
            warna=warna
        )

        db.session.add(data)
        db.session.commit()

        flash('Data kendaraan berhasil ditambahkan.', 'success')

    except ValueError:
        db.session.rollback()
        flash('Tahun pembuatan harus berupa angka.', 'danger')

    except Exception:
        db.session.rollback()
        flash('Gagal menambahkan data kendaraan.', 'danger')

    return redirect(url_for('masyarakat.kendaraan'))


@masyarakat_bp.route('/kendaraan/<int:id_kendaraan>/hapus', methods=['POST'])
@role_required('masyarakat')
def hapus_kendaraan(id_kendaraan):

    data = Kendaraan.query.filter_by(
        id_kendaraan=id_kendaraan,
        id_user=current_user.id_user
    ).first_or_404()

    pengajuan = Pengajuan.query.filter_by(
        id_kendaraan=id_kendaraan,
        id_user=current_user.id_user
    ).first()

    if pengajuan:
        flash(
            'Kendaraan tidak dapat dihapus karena sudah digunakan dalam pengajuan.',
            'danger'
        )
        return redirect(url_for('masyarakat.kendaraan'))

    try:
        db.session.delete(data)
        db.session.commit()

        flash('Data kendaraan berhasil dihapus.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal menghapus data kendaraan.', 'danger')

    return redirect(url_for('masyarakat.kendaraan'))


# PENGAJUAN LAYANAN

@masyarakat_bp.route('/pengajuan')
@role_required('masyarakat')
def pengajuan():

    data_sim = SIM.query.filter_by(
        id_user=current_user.id_user
    ).order_by(SIM.id_sim.desc()).all()

    data_kendaraan = Kendaraan.query.filter_by(
        id_user=current_user.id_user
    ).order_by(Kendaraan.id_kendaraan.desc()).all()

    return render_template(
        'masyarakat/pengajuan.html',
        data_sim=data_sim,
        data_kendaraan=data_kendaraan
    )


@masyarakat_bp.route('/pengajuan/tambah', methods=['POST'])
@role_required('masyarakat')
def tambah_pengajuan():

    jenis_layanan = request.form.get('jenis_layanan', '').strip()
    id_sim = request.form.get('id_sim', '').strip()
    id_kendaraan = request.form.get('id_kendaraan', '').strip()

    id_sim_value = None
    id_kendaraan_value = None

    if jenis_layanan == 'Perpanjangan SIM':

        if not id_sim.isdigit():
            flash('Pilih SIM yang akan diperpanjang.', 'danger')
            return redirect(url_for('masyarakat.pengajuan'))

        data_sim = SIM.query.filter_by(
            id_sim=int(id_sim),
            id_user=current_user.id_user
        ).first()

        if not data_sim:
            flash('Data SIM tidak ditemukan.', 'danger')
            return redirect(url_for('masyarakat.pengajuan'))

        pengajuan_sebelumnya = Pengajuan.query.filter_by(
            id_sim=data_sim.id_sim,
            id_user=current_user.id_user
        ).filter(
            Pengajuan.status_pengajuan.in_(['Draf', 'Diproses'])
        ).first()

        if pengajuan_sebelumnya:
            flash(
                'SIM ini masih memiliki pengajuan yang belum selesai.',
                'danger'
            )
            return redirect(url_for('masyarakat.pengajuan'))

        id_sim_value = data_sim.id_sim
        jumlah_bayar = TARIF_SIM

    elif jenis_layanan == 'Pengesahan STNK':

        if not id_kendaraan.isdigit():
            flash('Pilih kendaraan yang akan diproses.', 'danger')
            return redirect(url_for('masyarakat.pengajuan'))

        data_kendaraan = Kendaraan.query.filter_by(
            id_kendaraan=int(id_kendaraan),
            id_user=current_user.id_user
        ).first()

        if not data_kendaraan:
            flash('Data kendaraan tidak ditemukan.', 'danger')
            return redirect(url_for('masyarakat.pengajuan'))

        pengajuan_sebelumnya = Pengajuan.query.filter_by(
            id_kendaraan=data_kendaraan.id_kendaraan,
            id_user=current_user.id_user
        ).filter(
            Pengajuan.status_pengajuan.in_(['Draf', 'Diproses'])
        ).first()

        if pengajuan_sebelumnya:
            flash(
                'Kendaraan ini masih memiliki pengajuan yang belum selesai.',
                'danger'
            )
            return redirect(url_for('masyarakat.pengajuan'))

        id_kendaraan_value = data_kendaraan.id_kendaraan
        jumlah_bayar = TARIF_STNK

    else:
        flash('Jenis layanan tidak valid.', 'danger')
        return redirect(url_for('masyarakat.pengajuan'))

    try:
        data = Pengajuan(
            id_user=current_user.id_user,
            id_sim=id_sim_value,
            id_kendaraan=id_kendaraan_value,
            jenis_layanan=jenis_layanan,
            tanggal_pengajuan=date.today(),
            status_pengajuan='Draf'
        )

        db.session.add(data)
        db.session.flush()

        pembayaran = Pembayaran(
            id_pengajuan=data.id_pengajuan,
            kode_bayar='VA' + uuid4().hex[:12].upper(),
            jumlah_bayar=jumlah_bayar,
            metode_pembayaran='Virtual Account',
            status_pembayaran='Pending'
        )

        db.session.add(pembayaran)
        db.session.commit()

        flash(
            'Pengajuan berhasil dibuat. Silakan periksa riwayat pembayaran.',
            'success'
        )

        return redirect(url_for('masyarakat.riwayat'))

    except Exception:
        db.session.rollback()
        flash('Gagal membuat pengajuan.', 'danger')
        return redirect(url_for('masyarakat.pengajuan'))


# PEMBAYARAN

@masyarakat_bp.route('/pembayaran')
@role_required('masyarakat')
def pembayaran():

    return redirect(url_for('masyarakat.riwayat'))


# RIWAYAT PENGAJUAN

@masyarakat_bp.route('/riwayat')
@role_required('masyarakat')
def riwayat():

    data_pengajuan = Pengajuan.query.filter_by(
        id_user=current_user.id_user
    ).order_by(
        Pengajuan.id_pengajuan.desc()
    ).all()

    data_pembayaran = db.session.query(
        Pembayaran
    ).join(
        Pengajuan,
        Pembayaran.id_pengajuan == Pengajuan.id_pengajuan
    ).filter(
        Pengajuan.id_user == current_user.id_user
    ).order_by(
        Pembayaran.id_pembayaran.desc()
    ).all()

    return render_template(
        'masyarakat/riwayat.html',
        data_pengajuan=data_pengajuan,
        data_pembayaran=data_pembayaran
    )
