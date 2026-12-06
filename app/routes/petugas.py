
from flask import Blueprint, render_template, request, redirect, url_for, flash
from datetime import date, datetime

from app.extensions import db
from app.utils.decorators import role_required

from app.models.user import User
from app.models.pengajuan import Pengajuan
from app.models.tes import Tes
from app.models.pembayaran import Pembayaran
from app.models.pengiriman import Pengiriman


petugas_bp = Blueprint(
    'petugas',
    __name__,
    url_prefix='/petugas'
)


# DASHBOARD PETUGAS

@petugas_bp.route('/dashboard')
@role_required('petugas')
def dashboard():

    total_pengajuan = Pengajuan.query.count()

    pengajuan_draf = Pengajuan.query.filter_by(
        status_pengajuan='Draf'
    ).count()

    pengajuan_diproses = Pengajuan.query.filter_by(
        status_pengajuan='Diproses'
    ).count()

    total_pembayaran = Pembayaran.query.count()

    pembayaran_pending = Pembayaran.query.filter_by(
        status_pembayaran='Pending'
    ).count()

    total_pengiriman = Pengiriman.query.count()

    total_verifikasi = User.query.filter_by(
        role='masyarakat',
        status_verifikasi='Belum Diverifikasi'
    ).count()

    data_pengajuan = Pengajuan.query.order_by(
        Pengajuan.id_pengajuan.desc()
    ).limit(5).all()

    data_verifikasi = User.query.filter_by(
        role='masyarakat',
        status_verifikasi='Belum Diverifikasi'
    ).order_by(
        User.id_user.desc()
    ).limit(5).all()

    data_pembayaran = Pembayaran.query.order_by(
        Pembayaran.id_pembayaran.desc()
    ).limit(5).all()

    data_pengiriman = Pengiriman.query.order_by(
        Pengiriman.id_pengiriman.desc()
    ).limit(5).all()

    return render_template(
        'petugas/dashboard.html',
        total_pengajuan=total_pengajuan,
        pengajuan_draf=pengajuan_draf,
        pengajuan_diproses=pengajuan_diproses,
        total_pembayaran=total_pembayaran,
        pembayaran_pending=pembayaran_pending,
        total_pengiriman=total_pengiriman,
        total_verifikasi=total_verifikasi,
        pengajuan_terbaru=data_pengajuan,
        data_pengajuan=data_pengajuan,
        data_verifikasi=data_verifikasi,
        data_pembayaran=data_pembayaran,
        data_pengiriman=data_pengiriman
    )


# VERIFIKASI MASYARAKAT

@petugas_bp.route('/verifikasi')
@role_required('petugas')
def verifikasi():

    data_user = User.query.filter_by(
        role='masyarakat'
    ).order_by(
        User.id_user.desc()
    ).all()

    data_pengajuan = Pengajuan.query.order_by(
        Pengajuan.id_pengajuan.desc()
    ).all()

    return render_template(
        'petugas/verifikasi.html',
        data_user=data_user,
        data_pengajuan=data_pengajuan
    )


@petugas_bp.route('/verifikasi/user/<int:id_user>', methods=['POST'])
@role_required('petugas')
def verifikasi_user(id_user):

    data = User.query.filter_by(
        id_user=id_user,
        role='masyarakat'
    ).first_or_404()

    status = request.form.get(
        'status_verifikasi', ''
    ).strip()

    if status not in ['Terverifikasi', 'Ditolak']:
        flash('Status verifikasi tidak valid.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    try:
        data.status_verifikasi = status
        db.session.commit()

        flash('Status verifikasi berhasil diperbarui.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal memperbarui verifikasi.', 'danger')

    return redirect(url_for('petugas.verifikasi'))


# HASIL TES SIM

@petugas_bp.route('/tes/<int:id_pengajuan>', methods=['POST'])
@role_required('petugas')
def update_tes(id_pengajuan):

    data_pengajuan = Pengajuan.query.get_or_404(id_pengajuan)

    if data_pengajuan.jenis_layanan != 'Perpanjangan SIM':
        flash('Tes hanya diperlukan untuk perpanjangan SIM.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    if data_pengajuan.status_pengajuan in ['Selesai', 'Ditolak']:
        flash('Pengajuan sudah ditutup dan tidak dapat diubah.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    jenis_tes = request.form.get('jenis_tes', '').strip()
    hasil_tes = request.form.get('hasil_tes', '').strip()

    if jenis_tes not in ['E-Rikkes', 'E-PPSI']:
        flash('Jenis tes tidak valid.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    if hasil_tes not in ['Lulus', 'Tidak Lulus']:
        flash('Hasil tes tidak valid.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    data_tes = Tes.query.filter_by(
        id_pengajuan=id_pengajuan,
        jenis_tes=jenis_tes
    ).first()

    try:
        if data_tes:
            data_tes.hasil_tes = hasil_tes
            data_tes.tanggal_tes = date.today()

        else:
            data_tes = Tes(
                id_pengajuan=id_pengajuan,
                jenis_tes=jenis_tes,
                hasil_tes=hasil_tes,
                tanggal_tes=date.today()
            )

            db.session.add(data_tes)

        db.session.commit()
        flash('Hasil tes berhasil disimpan.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal menyimpan hasil tes.', 'danger')

    return redirect(url_for('petugas.verifikasi'))


# UPDATE STATUS PENGAJUAN

@petugas_bp.route('/pengajuan/<int:id_pengajuan>/status', methods=['POST'])
@role_required('petugas')
def update_status_pengajuan(id_pengajuan):

    data = Pengajuan.query.get_or_404(id_pengajuan)

    status = request.form.get(
        'status_pengajuan', ''
    ).strip()

    if status not in ['Diproses', 'Selesai', 'Ditolak']:
        flash('Status pengajuan tidak valid.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    if data.status_pengajuan in ['Selesai', 'Ditolak']:
        flash('Pengajuan sudah ditutup dan tidak dapat diubah.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    pemohon = User.query.filter_by(
        id_user=data.id_user
    ).first()

    if not pemohon:
        flash('Data masyarakat tidak ditemukan.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    pembayaran = Pembayaran.query.filter_by(
        id_pengajuan=id_pengajuan
    ).first()

    if status == 'Diproses':

        if pemohon.status_verifikasi != 'Terverifikasi':
            flash('Akun masyarakat belum terverifikasi.', 'danger')
            return redirect(url_for('petugas.verifikasi'))

        if not pembayaran or pembayaran.status_pembayaran != 'Lunas':
            flash('Pembayaran harus lunas sebelum pengajuan diproses.', 'danger')
            return redirect(url_for('petugas.verifikasi'))

    if status == 'Selesai':

        if not pembayaran or pembayaran.status_pembayaran != 'Lunas':
            flash('Pembayaran belum lunas.', 'danger')
            return redirect(url_for('petugas.verifikasi'))

        if data.jenis_layanan == 'Perpanjangan SIM':

            hasil_rikkes = Tes.query.filter_by(
                id_pengajuan=id_pengajuan,
                jenis_tes='E-Rikkes',
                hasil_tes='Lulus'
            ).first()

            hasil_ppsi = Tes.query.filter_by(
                id_pengajuan=id_pengajuan,
                jenis_tes='E-PPSI',
                hasil_tes='Lulus'
            ).first()

            if not hasil_rikkes or not hasil_ppsi:
                flash('Kedua tes SIM harus dinyatakan lulus.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

        pengiriman = Pengiriman.query.filter_by(
            id_pengajuan=id_pengajuan
        ).first()

        if not pengiriman or pengiriman.status_pengiriman != 'Sampai':
            flash('Dokumen belum sampai ke tujuan.', 'danger')
            return redirect(url_for('petugas.verifikasi'))

    try:
        data.status_pengajuan = status
        db.session.commit()

        flash('Status pengajuan berhasil diperbarui.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal memperbarui status pengajuan.', 'danger')

    return redirect(url_for('petugas.verifikasi'))


# KELOLA PEMBAYARAN

@petugas_bp.route('/pembayaran/<int:id_pengajuan>/status', methods=['POST'])
@role_required('petugas')
def update_pembayaran(id_pengajuan):

    data_pengajuan = Pengajuan.query.get_or_404(id_pengajuan)

    if data_pengajuan.status_pengajuan in ['Selesai', 'Ditolak']:
        flash('Pengajuan sudah ditutup.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    data = Pembayaran.query.filter_by(
        id_pengajuan=id_pengajuan
    ).first()

    if not data:
        flash('Data pembayaran tidak ditemukan.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    status = request.form.get(
        'status_pembayaran', ''
    ).strip()

    if status not in ['Pending', 'Lunas', 'Expired']:
        flash('Status pembayaran tidak valid.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    # Pembayaran tidak boleh dibatalkan jika dokumen sudah dikirim
    pengiriman = Pengiriman.query.filter_by(
        id_pengajuan=id_pengajuan
    ).first()

    if pengiriman and status != 'Lunas':
        flash('Pembayaran tidak dapat diubah karena dokumen sudah masuk proses pengiriman.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    try:
        data.status_pembayaran = status

        if status == 'Lunas':
            if not data.tanggal_bayar:
                data.tanggal_bayar = datetime.now()
        else:
            data.tanggal_bayar = None

        db.session.commit()

        flash('Status pembayaran berhasil diperbarui.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal memperbarui pembayaran.', 'danger')

    return redirect(url_for('petugas.verifikasi'))


# KELOLA PENGIRIMAN

@petugas_bp.route('/pengiriman/<int:id_pengajuan>', methods=['POST'])
@role_required('petugas')
def update_pengiriman(id_pengajuan):

    data_pengajuan = Pengajuan.query.get_or_404(id_pengajuan)

    if data_pengajuan.jenis_layanan not in [
        'Perpanjangan SIM',
        'Pengesahan STNK'
    ]:
        flash('Jenis layanan tidak valid untuk pengiriman.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    if data_pengajuan.status_pengajuan in ['Selesai', 'Ditolak']:
        flash('Pengajuan sudah ditutup.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    pembayaran = Pembayaran.query.filter_by(
        id_pengajuan=id_pengajuan
    ).first()

    if not pembayaran or pembayaran.status_pembayaran != 'Lunas':
        flash('Pembayaran harus lunas sebelum dokumen dikirim.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    if data_pengajuan.status_pengajuan != 'Diproses':
        flash('Pengajuan harus berstatus Diproses terlebih dahulu.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    no_resi = request.form.get('no_resi', '').strip()
    kurir = request.form.get('kurir', '').strip()
    alamat_tujuan = request.form.get('alamat_tujuan', '').strip()

    status_pengiriman = request.form.get(
        'status_pengiriman', 'Diproses'
    ).strip()

    if not all([no_resi, kurir, alamat_tujuan]):
        flash('Nomor resi, kurir, dan alamat wajib diisi.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    daftar_status = [
        'Diproses',
        'Dikirim',
        'Dalam Perjalanan',
        'Sampai'
    ]

    if status_pengiriman not in daftar_status:
        flash('Status pengiriman tidak valid.', 'danger')
        return redirect(url_for('petugas.verifikasi'))

    data_pengiriman = Pengiriman.query.filter_by(
        id_pengajuan=id_pengajuan
    ).first()

    try:
        if data_pengiriman:

            # Pengiriman yang sudah sampai tidak dapat diubah lagi
            if data_pengiriman.status_pengiriman == 'Sampai':
                flash('Dokumen sudah sampai dan data pengiriman tidak dapat diubah.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

            urutan_status = {
                'Diproses': 1,
                'Dikirim': 2,
                'Dalam Perjalanan': 3,
                'Sampai': 4
            }

            status_lama = data_pengiriman.status_pengiriman

            if status_lama not in urutan_status:
                flash('Status pengiriman sebelumnya tidak valid. Periksa data pengiriman.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

            if urutan_status[status_pengiriman] < urutan_status[status_lama]:
                flash('Status pengiriman tidak boleh dimundurkan.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

            resi_dipakai = Pengiriman.query.filter(
                Pengiriman.no_resi == no_resi,
                Pengiriman.id_pengiriman != data_pengiriman.id_pengiriman
            ).first()

            if resi_dipakai:
                flash('Nomor resi sudah digunakan.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

            data_pengiriman.no_resi = no_resi
            data_pengiriman.kurir = kurir
            data_pengiriman.alamat_tujuan = alamat_tujuan
            data_pengiriman.status_pengiriman = status_pengiriman

        else:

            if status_pengiriman != 'Diproses':
                flash('Pengiriman baru harus dimulai dari status Diproses.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

            if Pengiriman.query.filter_by(no_resi=no_resi).first():
                flash('Nomor resi sudah digunakan.', 'danger')
                return redirect(url_for('petugas.verifikasi'))

            data_pengiriman = Pengiriman(
                id_pengajuan=id_pengajuan,
                no_resi=no_resi,
                kurir=kurir,
                alamat_tujuan=alamat_tujuan,
                status_pengiriman=status_pengiriman
            )

            db.session.add(data_pengiriman)

        db.session.commit()

        flash('Data pengiriman berhasil diperbarui.', 'success')

    except Exception:
        db.session.rollback()
        flash('Gagal memperbarui data pengiriman.', 'danger')

    return redirect(url_for('petugas.verifikasi'))
