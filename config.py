import os
from datetime import timedelta
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv


load_dotenv(override=True)

BASE_DIR = Path(__file__).resolve().parent


def _database_uri():
    user = os.getenv("DB_USER", "")

    password = quote_plus(
        os.getenv("DB_PASSWORD", "")
    )

    host = os.getenv(
        "DB_HOST",
        "localhost",
    )

    port = os.getenv(
        "DB_PORT",
        "3306",
    )

    database = os.getenv(
        "DB_NAME",
        "",
    )

    return (
        f"mysql+pymysql://"
        f"{user}:{password}@{host}:{port}/"
        f"{database}?charset=utf8mb4"
    )


class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "dev-only-change-this-key",
    )

    SQLALCHEMY_DATABASE_URI = (
        _database_uri()
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 240,
        "pool_timeout": 20,
        "pool_size": 3,
        "max_overflow": 2,
        "connect_args": {
            "connect_timeout": 15,
            "read_timeout": 30,
            "write_timeout": 30,
        },
    }

    TOKEN_MINUTES = int(
        os.getenv(
            "TOKEN_MINUTES",
            "30",
        )
    )

    SESSION_COOKIE_HTTPONLY = True

    SESSION_COOKIE_SAMESITE = "Lax"

    SESSION_COOKIE_SECURE = (
        os.getenv(
            "SESSION_COOKIE_SECURE",
            "false",
        ).lower()
        == "true"
    )

    PERMANENT_SESSION_LIFETIME = (
        timedelta(hours=12)
    )

    # ==============================
    # CONFIGURACIÓN DE SUBIDAS
    # ==============================

    MAX_CONTENT_LENGTH = (
        20 * 1024 * 1024
    )

    UPLOAD_FOLDER_ARTISTAS = (
        BASE_DIR
        / "static"
        / "uploads"
        / "artistas"
    )

    UPLOAD_FOLDER_ALBUMES = (
        BASE_DIR
        / "static"
        / "uploads"
        / "albumes"
    )

    UPLOAD_FOLDER_CANCIONES_IMAGENES = (
        BASE_DIR
        / "static"
        / "uploads"
        / "canciones"
        / "imagenes"
    )

    UPLOAD_FOLDER_CANCIONES_AUDIOS = (
        BASE_DIR
        / "static"
        / "uploads"
        / "canciones"
        / "audios"
    )