
from flask import Flask, render_template

from app.config import Config
from app.extensions import db, migrate, login_manager


def create_app():

    app = Flask(__name__)

    # Konfigurasi aplikasi
    app.config.from_object(Config)

    # Hubungkan database dan login
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Import model agar dikenali SQLAlchemy
    from app import models

    # Import blueprint
    from app.routes.auth import auth
    from app.routes.masyarakat import masyarakat_bp
    from app.routes.petugas import petugas_bp
    from app.routes.admin import admin_bp

    # Daftarkan blueprint
    app.register_blueprint(auth)
    app.register_blueprint(masyarakat_bp)
    app.register_blueprint(petugas_bp)
    app.register_blueprint(admin_bp)

    # Halaman utama
    @app.route('/')
    def index():
        return render_template('index.html')

    # Halaman tidak memiliki izin
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('index.html'), 403

    # Halaman tidak ditemukan
    @app.errorhandler(404)
    def not_found(error):
        return render_template('index.html'), 404

    return app
