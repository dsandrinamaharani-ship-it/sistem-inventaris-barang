
import os
from flask import Flask
from app.models import db, Admin


def create_app():
    app = Flask(__name__)

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventaris.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Kunci untuk mengamankan session login
    app.config['SECRET_KEY'] = os.environ.get(
        'SECRET_KEY',
        'kunci-rahasia-development-ganti-nanti'
    )

    db.init_app(app)

    from app.routes import main
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()

    return app
