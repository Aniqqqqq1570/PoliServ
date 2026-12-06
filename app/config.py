
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv(
        'SECRET_KEY',
        'poliserv-secret-key-2026'
    )

    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql+pg8000://postgres:-@localhost:5432/poliserv_db'
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
