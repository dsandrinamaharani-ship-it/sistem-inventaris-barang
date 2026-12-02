
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models import db, Barang, Transaksi, Admin
from flask import make_response
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from datetime import datetime

main = Blueprint('main', __name__)

@main.before_request
def wajib_login():
    if request.endpoint in ('main.login', 'main.logout', 'static'):
        return

    # API tidak menggunakan session login
    if request.path.startswith('/api/'):
        return

    if 'admin_id' not in session:
        return redirect(url_for('main.login'))

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        admin = Admin.query.filter_by(username=username).first()

        if admin and admin.check_password(password):
            session.clear()
            session['admin_id'] = admin.id
            return redirect(url_for('main.index'))

        flash('Username atau password salah.')

    return render_template('login.html')


@main.route('/logout')
def logout():
    session.clear()
    flash('Kamu berhasil logout.')
    return redirect(url_for('main.login'))


# =========================
# MANAJEMEN PENGGUNA
# =========================

@main.route('/pengguna', methods=['GET', 'POST'])
def pengguna():
    error = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            error = 'Username dan password wajib diisi.'

        elif len(password) < 6:
            error = 'Password minimal 6 karakter.'

        elif Admin.query.filter_by(username=username).first():
            error = 'Username sudah digunakan.'

        else:
            akun_baru = Admin(username=username)
            akun_baru.set_password(password)

            db.session.add(akun_baru)
            db.session.commit()

            flash('Pengguna berhasil ditambahkan.', 'success')
            return redirect(url_for('main.pengguna'))

    daftar_pengguna = Admin.query.order_by(
        Admin.username.asc()
    ).all()

    return render_template(
        'pengguna.html',
        daftar_pengguna=daftar_pengguna,
        error=error
    )


# EDIT PENGGUNA
@main.route('/pengguna/edit/<int:id>', methods=['GET', 'POST'])
def edit_pengguna(id):
    akun = Admin.query.get_or_404(id)
    error = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        username_sama = Admin.query.filter(
            Admin.username == username,
            Admin.id != akun.id
        ).first()

        if not username:
            error = 'Username wajib diisi.'

        elif username_sama:
            error = 'Username sudah digunakan.'

        elif password and len(password) < 6:
            error = 'Password minimal 6 karakter.'

        else:
            akun.username = username

            if password:
                akun.set_password(password)

            db.session.commit()

            flash('Data pengguna berhasil diperbarui.', 'success')
            return redirect(url_for('main.pengguna'))

    return render_template(
        'edit_pengguna.html',
        akun=akun,
        error=error
    )


# HAPUS PENGGUNA
@main.route('/pengguna/hapus/<int:id>', methods=['POST'])
def hapus_pengguna(id):
    akun = Admin.query.get_or_404(id)

    if akun.id == session.get('admin_id'):
        flash('Akun yang sedang digunakan tidak dapat dihapus.', 'error')
        return redirect(url_for('main.pengguna'))

    if Admin.query.count() <= 1:
        flash('Minimal harus ada satu akun pengguna.', 'error')
        return redirect(url_for('main.pengguna'))

    db.session.delete(akun)
    db.session.commit()

    flash('Pengguna berhasil dihapus.', 'success')
    return redirect(url_for('main.pengguna'))



@main.route('/')
def index():
    total_barang = db.session.query(
        db.func.coalesce(db.func.sum(Barang.jumlah), 0)
    ).scalar()

    barang_masuk = db.session.query(
        db.func.coalesce(db.func.sum(Transaksi.jumlah), 0)
    ).filter_by(jenis='masuk').scalar()

    barang_keluar = db.session.query(
        db.func.coalesce(db.func.sum(Transaksi.jumlah), 0)
    ).filter_by(jenis='keluar').scalar()

    # Barang dengan stok menipis (5 atau kurang)
    barang_menipis = Barang.query.filter(
        Barang.jumlah <= 5
    ).order_by(Barang.jumlah.asc()).all()

    # 5 transaksi terbaru
    transaksi_terbaru = Transaksi.query.order_by(
        Transaksi.tanggal.desc()
    ).limit(5).all()

    # Membuat daftar 6 bulan terakhir
    sekarang = datetime.now()
    daftar_bulan = []

    for i in range(5, -1, -1):
        tahun = sekarang.year
        bulan = sekarang.month - i

        while bulan <= 0:
            bulan += 12
            tahun -= 1

        daftar_bulan.append(
            f"{tahun}-{bulan:02d}"
        )

    # Mengambil data transaksi
    data_transaksi = Transaksi.query.filter(
        Transaksi.tanggal >= datetime.strptime(
            daftar_bulan[0] + "-01", "%Y-%m-%d"
        )
    ).all()

    # Menyiapkan data grafik
    data_masuk = {bulan: 0 for bulan in daftar_bulan}
    data_keluar = {bulan: 0 for bulan in daftar_bulan}

    for trx in data_transaksi:
        bulan_transaksi = trx.tanggal.strftime('%Y-%m')

        if bulan_transaksi in data_masuk:
            if trx.jenis == 'masuk':
                data_masuk[bulan_transaksi] += trx.jumlah

            elif trx.jenis == 'keluar':
                data_keluar[bulan_transaksi] += trx.jumlah

    nama_bulan = [
        'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
        'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'
    ]

    label_bulan = [
        nama_bulan[int(bulan[5:7]) - 1]
        for bulan in daftar_bulan
    ]

    return render_template(
        'index.html',
        total_barang=total_barang,
        barang_masuk=barang_masuk,
        barang_keluar=barang_keluar,
        barang_menipis=barang_menipis,
        transaksi_terbaru=transaksi_terbaru,
        label_bulan=label_bulan,
        data_masuk=list(data_masuk.values()),
        data_keluar=list(data_keluar.values())
    )


@main.route('/barang')
def data_barang():
    kata_kunci = request.args.get('q', '').strip()
    kategori = request.args.get('kategori', '').strip()
    kondisi = request.args.get('kondisi', '').strip()

    query = Barang.query

    if kata_kunci:
        query = query.filter(
            db.or_(
                Barang.kode_barang.ilike(f'%{kata_kunci}%'),
                Barang.nama_barang.ilike(f'%{kata_kunci}%'),
                Barang.kategori.ilike(f'%{kata_kunci}%')
            )
        )

    if kategori:
        query = query.filter_by(kategori=kategori)

    if kondisi:
        query = query.filter_by(kondisi=kondisi)

    barang = query.order_by(Barang.nama_barang.asc()).all()

    daftar_kategori = [
        hasil[0] for hasil in
        db.session.query(Barang.kategori).distinct().all()
    ]

    daftar_kondisi = [
        hasil[0] for hasil in
        db.session.query(Barang.kondisi).distinct().all()
    ]

    return render_template(
        'data_barang.html',
        barang=barang,
        kata_kunci=kata_kunci,
        kategori=kategori,
        kondisi=kondisi,
        daftar_kategori=daftar_kategori,
        daftar_kondisi=daftar_kondisi
    )



@main.route('/barang/tambah', methods=['GET', 'POST'])
def tambah_barang():
    error = None

    if request.method == 'POST':
        kode_barang = request.form.get('kode_barang', '').strip()
        nama_barang = request.form.get('nama_barang', '').strip()
        kategori = request.form.get('kategori', '').strip()
        kondisi = request.form.get('kondisi', '').strip()
        lokasi = request.form.get('lokasi', '').strip()
        jumlah_input = request.form.get('jumlah', '').strip()

        if not all([kode_barang, nama_barang, kategori,
                    kondisi, lokasi, jumlah_input]):
            error = 'Semua kolom wajib diisi.'

        elif not jumlah_input.isdigit():
            error = 'Jumlah barang harus berupa angka bulat positif atau nol.'

        elif Barang.query.filter_by(kode_barang=kode_barang).first():
            error = 'Kode barang sudah digunakan. Gunakan kode lain.'

        else:
            barang_baru = Barang(
                kode_barang=kode_barang,
                nama_barang=nama_barang,
                kategori=kategori,
                jumlah=int(jumlah_input),
                kondisi=kondisi,
                lokasi=lokasi
            )

            db.session.add(barang_baru)
            db.session.commit()

            return redirect(url_for('main.data_barang'))

    return render_template(
        'tambah_barang.html',
        error=error
    )



@main.route('/barang/edit/<int:id>', methods=['GET', 'POST'])
def edit_barang(id):
    item = Barang.query.get_or_404(id)
    error = None

    if request.method == 'POST':
        kode_barang = request.form.get('kode_barang', '').strip()
        nama_barang = request.form.get('nama_barang', '').strip()
        kategori = request.form.get('kategori', '').strip()
        kondisi = request.form.get('kondisi', '').strip()
        lokasi = request.form.get('lokasi', '').strip()
        jumlah_input = request.form.get('jumlah', '').strip()

        if not all([kode_barang, nama_barang, kategori,
                    kondisi, lokasi, jumlah_input]):
            error = 'Semua kolom wajib diisi.'

        elif not jumlah_input.isdigit():
            error = 'Jumlah harus berupa angka bulat positif atau nol.'

        else:
            kode_sama = Barang.query.filter(
                Barang.kode_barang == kode_barang,
                Barang.id != item.id
            ).first()

            if kode_sama:
                error = 'Kode barang sudah digunakan barang lain.'
            else:
                item.kode_barang = kode_barang
                item.nama_barang = nama_barang
                item.kategori = kategori
                item.jumlah = int(jumlah_input)
                item.kondisi = kondisi
                item.lokasi = lokasi

                db.session.commit()

                return redirect(url_for('main.data_barang'))

    return render_template(
        'edit_barang.html',
        item=item,
        error=error
    )




@main.route('/barang/hapus/<int:id>', methods=['POST'])
def hapus_barang(id):
    item = Barang.query.get_or_404(id)

    # Memeriksa apakah barang memiliki riwayat transaksi
    transaksi_terkait = Transaksi.query.filter_by(
        barang_id=item.id
    ).first()

    if transaksi_terkait:
        flash(
            'Barang tidak dapat dihapus karena masih memiliki riwayat transaksi.',
            'error'
        )
        return redirect(url_for('main.data_barang'))

    db.session.delete(item)
    db.session.commit()

    flash('Data barang berhasil dihapus.', 'success')

    return redirect(url_for('main.data_barang'))


@main.route('/transaksi/<jenis>', methods=['GET', 'POST'])
def transaksi_barang(jenis):
    if jenis not in ['masuk', 'keluar']:
        return 'Jenis transaksi tidak valid', 404

    daftar_barang = Barang.query.all()
    error = None

    if request.method == 'POST':
        barang_id = int(request.form['barang_id'])
        jumlah = int(request.form['jumlah'])
        keterangan = request.form.get('keterangan', '')

        item = Barang.query.get_or_404(barang_id)

        if jumlah <= 0:
            error = 'Jumlah harus lebih dari 0.'

        elif jenis == 'keluar' and jumlah > item.jumlah:
            error = 'Stok tidak mencukupi.'

        else:
            if jenis == 'masuk':
                item.jumlah += jumlah
            else:
                item.jumlah -= jumlah

            transaksi = Transaksi(
                barang_id=item.id,
                jenis=jenis,
                jumlah=jumlah,
                keterangan=keterangan
            )

            db.session.add(transaksi)
            db.session.commit()

            return redirect(url_for(
                'main.data_barang'
            ))

    return render_template(
        'transaksi.html',
        jenis=jenis,
        barang=daftar_barang,
        error=error
    )

@main.route('/riwayat')
def riwayat_transaksi():
    transaksi = Transaksi.query.order_by(
        Transaksi.tanggal.desc()
    ).all()

    return render_template(
        'riwayat.html',
        transaksi=transaksi
    )


# =========================
# HALAMAN LAPORAN
# =========================

@main.route('/laporan')
def halaman_laporan():

    tanggal_mulai = request.args.get('mulai', '').strip()
    tanggal_selesai = request.args.get('selesai', '').strip()
    jenis = request.args.get('jenis', '').strip()

    query = Transaksi.query

    # Filter tanggal mulai
    if tanggal_mulai:
        try:
            mulai = datetime.strptime(tanggal_mulai, '%Y-%m-%d')
            query = query.filter(Transaksi.tanggal >= mulai)
        except ValueError:
            tanggal_mulai = ''

    # Filter tanggal selesai (termasuk seluruh hari tersebut)
    if tanggal_selesai:
        try:
            selesai = datetime.strptime(
                tanggal_selesai, '%Y-%m-%d'
            )
            from datetime import timedelta
            batas_selesai = selesai + timedelta(days=1)

            query = query.filter(
                Transaksi.tanggal < batas_selesai
            )
        except ValueError:
            tanggal_selesai = ''

    # Filter jenis transaksi
    if jenis in ['masuk', 'keluar']:
        query = query.filter_by(jenis=jenis)
    else:
        jenis = ''

    daftar_transaksi = query.order_by(
        Transaksi.tanggal.desc()
    ).all()

    # Menghitung total transaksi
    total_masuk = sum(
        trx.jumlah for trx in daftar_transaksi
        if trx.jenis == 'masuk'
    )

    total_keluar = sum(
        trx.jumlah for trx in daftar_transaksi
        if trx.jenis == 'keluar'
    )

    # Data stok barang
    daftar_barang = Barang.query.order_by(
        Barang.nama_barang.asc()
    ).all()

    total_stok = sum(
        item.jumlah for item in daftar_barang
    )

    jumlah_jenis_barang = len(daftar_barang)

    return render_template(
        'laporan.html',
        daftar_transaksi=daftar_transaksi,
        daftar_barang=daftar_barang,
        total_masuk=total_masuk,
        total_keluar=total_keluar,
        total_stok=total_stok,
        jumlah_jenis_barang=jumlah_jenis_barang,
        tanggal_mulai=tanggal_mulai,
        tanggal_selesai=tanggal_selesai,
        jenis=jenis
    )


# =========================
# CETAK PDF LAPORAN TRANSAKSI
# =========================

@main.route('/laporan/transaksi/pdf')
def cetak_laporan_transaksi_pdf():

    tanggal_mulai = request.args.get('mulai', '').strip()
    tanggal_selesai = request.args.get('selesai', '').strip()
    jenis = request.args.get('jenis', '').strip()

    query = Transaksi.query

    if tanggal_mulai:
        try:
            mulai = datetime.strptime(tanggal_mulai, '%Y-%m-%d')
            query = query.filter(Transaksi.tanggal >= mulai)
        except ValueError:
            return 'Format tanggal mulai tidak valid.', 400

    if tanggal_selesai:
        try:
            selesai = datetime.strptime(
                tanggal_selesai, '%Y-%m-%d'
            )
            from datetime import timedelta
            query = query.filter(
                Transaksi.tanggal < selesai + timedelta(days=1)
            )
        except ValueError:
            return 'Format tanggal selesai tidak valid.', 400

    if jenis in ['masuk', 'keluar']:
        query = query.filter_by(jenis=jenis)
    elif jenis:
        return 'Jenis transaksi tidak valid.', 400

    daftar_transaksi = query.order_by(
        Transaksi.tanggal.desc()
    ).all()

    buffer = BytesIO()

    dokumen = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    elemen = []
    styles = getSampleStyleSheet()

    elemen.append(
        Paragraph('LAPORAN TRANSAKSI INVENTARIS', styles['Title'])
    )
    elemen.append(Spacer(1, 12))

    elemen.append(
        Paragraph(
            f'Tanggal Cetak: {datetime.now().strftime("%d-%m-%Y %H:%M")}',
            styles['Normal']
        )
    )

    elemen.append(Spacer(1, 15))

    total_masuk = sum(
        trx.jumlah for trx in daftar_transaksi
        if trx.jenis == 'masuk'
    )

    total_keluar = sum(
        trx.jumlah for trx in daftar_transaksi
        if trx.jenis == 'keluar'
    )

    elemen.append(
        Paragraph(
            f'Total Barang Masuk: {total_masuk} | '
            f'Total Barang Keluar: {total_keluar}',
            styles['Normal']
        )
    )

    elemen.append(Spacer(1, 15))

    data = [[
        'No', 'Tanggal', 'Kode Barang', 'Nama Barang',
        'Jenis', 'Jumlah', 'Keterangan'
    ]]

    for nomor, trx in enumerate(daftar_transaksi, start=1):
        data.append([
            str(nomor),
            trx.tanggal.strftime('%d-%m-%Y %H:%M'),
            trx.barang.kode_barang,
            trx.barang.nama_barang,
            trx.jenis.capitalize(),
            str(trx.jumlah),
            trx.keterangan or '-'
        ])

    tabel = Table(data, repeatRows=1)

    tabel.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e40af')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.white, colors.HexColor('#eff6ff')])
    ]))

    elemen.append(tabel)
    dokumen.build(elemen)

    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = (
        'attachment; filename=laporan_transaksi.pdf'
    )

    return response

@main.route('/laporan/pdf')
def cetak_laporan_pdf():
    barang = Barang.query.order_by(
        Barang.nama_barang.asc()
    ).all()

    buffer = BytesIO()

    dokumen = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    elemen = []
    styles = getSampleStyleSheet()

    elemen.append(
        Paragraph("LAPORAN DATA INVENTARIS BARANG", styles['Title'])
    )

    elemen.append(Spacer(1, 12))

    tanggal_cetak = datetime.now().strftime('%d-%m-%Y %H:%M')

    elemen.append(
        Paragraph(f"Tanggal Cetak: {tanggal_cetak}", styles['Normal'])
    )

    elemen.append(Spacer(1, 20))

    data = [
        ['No', 'Kode Barang', 'Nama Barang', 'Kategori',
         'Jumlah', 'Kondisi', 'Lokasi']
    ]

    for nomor, item in enumerate(barang, start=1):
        data.append([
            str(nomor),
            item.kode_barang,
            item.nama_barang,
            item.kategori,
            str(item.jumlah),
            item.kondisi,
            item.lokasi
        ])

    tabel = Table(data, repeatRows=1)

    tabel.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e293b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),
         [colors.white, colors.HexColor('#f1f5f9')])
    ]))

    elemen.append(tabel)

    dokumen.build(elemen)

    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = (
        'attachment; filename=laporan_inventaris.pdf'
    )

    return response


# API: Menampilkan seluruh data barang
@main.route('/api/barang', methods=['GET'])
def api_data_barang():
    try:
        daftar_barang = Barang.query.order_by(
            Barang.nama_barang.asc()
        ).all()

        hasil = []

        for item in daftar_barang:
            hasil.append({
                'id': item.id,
                'kode_barang': item.kode_barang,
                'nama_barang': item.nama_barang,
                'kategori': item.kategori,
                'jumlah': item.jumlah,
                'kondisi': item.kondisi,
                'lokasi': item.lokasi
            })

        return {
            'status': 'success',
            'jumlah_data': len(hasil),
            'data': hasil
        }, 200

    except Exception:
        db.session.rollback()

        return {
            'status': 'error',
            'pesan': 'Terjadi kesalahan saat mengambil data barang.'
        }, 500




# API: Menambahkan data barang
@main.route('/api/barang', methods=['POST'])
def api_tambah_barang():
    try:
        data = request.get_json(silent=True)

        # Memeriksa data JSON
        if not isinstance(data, dict) or not data:
            return {
                'status': 'error',
                'pesan': 'Data JSON wajib dikirim.'
            }, 400

        # Memeriksa kolom wajib
        kolom_wajib = [
            'kode_barang',
            'nama_barang',
            'kategori',
            'jumlah',
            'kondisi',
            'lokasi'
        ]

        for kolom in kolom_wajib:
            nilai = data.get(kolom)

            if nilai is None or (
                isinstance(nilai, str) and not nilai.strip()
            ):
                return {
                    'status': 'error',
                    'pesan': f'{kolom} wajib diisi.'
                }, 400

        # Memeriksa tipe data kolom teks
        field_teks = [
            'kode_barang',
            'nama_barang',
            'kategori',
            'kondisi',
            'lokasi'
        ]

        for field in field_teks:
            if not isinstance(data[field], str):
                return {
                    'status': 'error',
                    'pesan': f'{field} harus berupa teks.'
                }, 400

        # Memeriksa jumlah barang
        if (
            isinstance(data['jumlah'], bool)
            or not isinstance(data['jumlah'], int)
            or data['jumlah'] < 0
        ):
            return {
                'status': 'error',
                'pesan': 'Jumlah harus berupa angka bulat positif atau nol.'
            }, 400

        # Memeriksa kode barang duplikat
        kode = data['kode_barang'].strip()

        if Barang.query.filter_by(kode_barang=kode).first():
            return {
                'status': 'error',
                'pesan': 'Kode barang sudah digunakan.'
            }, 400

        # Menambahkan barang baru
        barang_baru = Barang(
            kode_barang=kode,
            nama_barang=data['nama_barang'].strip(),
            kategori=data['kategori'].strip(),
            jumlah=data['jumlah'],
            kondisi=data['kondisi'].strip(),
            lokasi=data['lokasi'].strip()
        )

        db.session.add(barang_baru)
        db.session.commit()

        return {
            'status': 'success',
            'pesan': 'Barang berhasil ditambahkan.',
            'data': {
                'id': barang_baru.id,
                'kode_barang': barang_baru.kode_barang,
                'nama_barang': barang_baru.nama_barang,
                'jumlah': barang_baru.jumlah
            }
        }, 201

    except Exception:
        db.session.rollback()

        return {
            'status': 'error',
            'pesan': 'Terjadi kesalahan saat menambahkan barang.'
        }, 500

# API: Mengubah data barang
@main.route('/api/barang/<int:id>', methods=['PUT'])
def api_edit_barang(id):
    try:
        item = db.session.get(Barang, id)

        if item is None:
            return {
                'status': 'error',
                'pesan': 'Barang tidak ditemukan.'
            }, 404

        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not data:
            return {
                'status': 'error',
                'pesan': 'Data JSON wajib dikirim.'
            }, 400

        kolom_wajib = [
            'kode_barang',
            'nama_barang',
            'kategori',
            'jumlah',
            'kondisi',
            'lokasi'
        ]

        for kolom in kolom_wajib:
            nilai = data.get(kolom)

            if nilai is None or (
                isinstance(nilai, str) and not nilai.strip()
            ):
                return {
                    'status': 'error',
                    'pesan': f'{kolom} wajib diisi.'
                }, 400

        # Memeriksa tipe data kolom teks
        kolom_teks = [
            'kode_barang',
            'nama_barang',
            'kategori',
            'kondisi',
            'lokasi'
        ]

        for kolom in kolom_teks:
            if not isinstance(data[kolom], str):
                return {
                    'status': 'error',
                    'pesan': f'{kolom} harus berupa teks.'
                }, 400

        # Memeriksa jumlah barang
        if (
            isinstance(data['jumlah'], bool)
            or not isinstance(data['jumlah'], int)
            or data['jumlah'] < 0
        ):
            return {
                'status': 'error',
                'pesan': 'Jumlah harus berupa angka bulat positif atau nol.'
            }, 400

        kode = data['kode_barang'].strip()

        # Memeriksa kode barang duplikat
        kode_sama = Barang.query.filter(
            Barang.kode_barang == kode,
            Barang.id != item.id
        ).first()

        if kode_sama:
            return {
                'status': 'error',
                'pesan': 'Kode barang sudah digunakan.'
            }, 400

        # Memperbarui data barang
        item.kode_barang = kode
        item.nama_barang = data['nama_barang'].strip()
        item.kategori = data['kategori'].strip()
        item.jumlah = data['jumlah']
        item.kondisi = data['kondisi'].strip()
        item.lokasi = data['lokasi'].strip()

        db.session.commit()

        return {
            'status': 'success',
            'pesan': 'Barang berhasil diperbarui.',
            'data': {
                'id': item.id,
                'kode_barang': item.kode_barang,
                'nama_barang': item.nama_barang,
                'kategori': item.kategori,
                'jumlah': item.jumlah,
                'kondisi': item.kondisi,
                'lokasi': item.lokasi
            }
        }, 200

    except Exception:
        db.session.rollback()

        return {
            'status': 'error',
            'pesan': 'Terjadi kesalahan saat memperbarui barang.'
        }, 500

# API: Menghapus data barang
@main.route('/api/barang/<int:id>', methods=['DELETE'])
def api_hapus_barang(id):
    try:
        item = db.session.get(Barang, id)

        if item is None:
            return {
                'status': 'error',
                'pesan': 'Barang tidak ditemukan.'
            }, 404

        # Memeriksa riwayat transaksi
        transaksi_terkait = Transaksi.query.filter_by(
            barang_id=item.id
        ).first()

        if transaksi_terkait:
            return {
                'status': 'error',
                'pesan': 'Barang tidak dapat dihapus karena memiliki riwayat transaksi.'
            }, 400

        db.session.delete(item)
        db.session.commit()

        return {
            'status': 'success',
            'pesan': 'Barang berhasil dihapus.'
        }, 200

    except Exception:
        db.session.rollback()

        return {
            'status': 'error',
            'pesan': 'Terjadi kesalahan saat menghapus barang.'
        }, 500


# API: Menambahkan transaksi barang masuk dan keluar
@main.route('/api/transaksi', methods=['POST'])
def api_tambah_transaksi():
    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict) or not data:
            return {
                'status': 'error',
                'pesan': 'Data JSON wajib dikirim.'
            }, 400

        kolom_wajib = [
            'barang_id',
            'jenis',
            'jumlah'
        ]

        for kolom in kolom_wajib:
            if kolom not in data or data[kolom] is None:
                return {
                    'status': 'error',
                    'pesan': f'{kolom} wajib diisi.'
                }, 400

        # Validasi barang_id
        if (
            isinstance(data['barang_id'], bool)
            or not isinstance(data['barang_id'], int)
            or data['barang_id'] <= 0
        ):
            return {
                'status': 'error',
                'pesan': 'barang_id harus berupa angka bulat positif.'
            }, 400

        # Validasi jenis transaksi
        jenis = data['jenis']

        if not isinstance(jenis, str) or jenis not in ['masuk', 'keluar']:
            return {
                'status': 'error',
                'pesan': 'Jenis transaksi harus masuk atau keluar.'
            }, 400

        # Validasi jumlah
        jumlah = data['jumlah']

        if (
            isinstance(jumlah, bool)
            or not isinstance(jumlah, int)
            or jumlah <= 0
        ):
            return {
                'status': 'error',
                'pesan': 'Jumlah transaksi harus berupa angka bulat positif.'
            }, 400

        # Mencari barang
        item = db.session.get(Barang, data['barang_id'])

        if item is None:
            return {
                'status': 'error',
                'pesan': 'Barang tidak ditemukan.'
            }, 404

        # Validasi stok barang keluar
        if jenis == 'keluar' and jumlah > item.jumlah:
            return {
                'status': 'error',
                'pesan': 'Stok tidak mencukupi.'
            }, 400

        # Memperbarui stok
        if jenis == 'masuk':
            item.jumlah += jumlah
        else:
            item.jumlah -= jumlah

        # Menyimpan riwayat transaksi
        transaksi = Transaksi(
            barang_id=item.id,
            jenis=jenis,
            jumlah=jumlah,
            keterangan=str(data.get('keterangan', '')).strip()
        )

        db.session.add(transaksi)
        db.session.commit()

        return {
            'status': 'success',
            'pesan': 'Transaksi berhasil disimpan.',
            'data': {
                'id': transaksi.id,
                'barang_id': item.id,
                'nama_barang': item.nama_barang,
                'jenis': transaksi.jenis,
                'jumlah': transaksi.jumlah,
                'stok_sekarang': item.jumlah
            }
        }, 201

    except Exception:
        db.session.rollback()

        return {
            'status': 'error',
            'pesan': 'Terjadi kesalahan saat menyimpan transaksi.'
        }, 500
