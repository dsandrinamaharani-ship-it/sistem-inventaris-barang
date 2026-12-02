
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Barang(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    kode_barang = db.Column(db.String(20), unique=True, nullable=False)
    nama_barang = db.Column(db.String(100), nullable=False)
    kategori = db.Column(db.String(50), nullable=False)
    jumlah = db.Column(db.Integer, nullable=False, default=0)
    kondisi = db.Column(db.String(30), nullable=False)
    lokasi = db.Column(db.String(100), nullable=False)

from datetime import datetime

class Transaksi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    barang_id = db.Column(
        db.Integer,
        db.ForeignKey('barang.id'),
        nullable=False
    )
    jenis = db.Column(db.String(20), nullable=False)
    jumlah = db.Column(db.Integer, nullable=False)
    tanggal = db.Column(
        db.DateTime,
        default=datetime.now
    )
    keterangan = db.Column(db.String(200))

    barang = db.relationship('Barang', backref='transaksi')

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)