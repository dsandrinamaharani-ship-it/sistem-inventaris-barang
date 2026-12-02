
from app import create_app
from app.models import db, Admin
from getpass import getpass

app = create_app()

with app.app_context():
    username = input("Masukkan username admin: ").strip()

    if not username:
        print("Username tidak boleh kosong.")

    elif Admin.query.filter_by(username=username).first():
        print("Username sudah digunakan.")

    else:
        password = getpass("Masukkan password admin: ")
        konfirmasi = getpass("Konfirmasi password: ")

        if not password:
            print("Password tidak boleh kosong.")

        elif password != konfirmasi:
            print("Password tidak cocok.")

        else:
            admin = Admin(username=username)
            admin.set_password(password)

            db.session.add(admin)
            db.session.commit()

            print("Akun admin berhasil dibuat!")
