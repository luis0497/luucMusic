from datetime import datetime

from extensions import db


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    nombre = db.Column(
        db.String(100),
        nullable=False,
    )

    usuario = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
    )

    correo = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
    )

    rol = db.Column(
        db.String(20),
        nullable=False,
        default="usuario",
    )

    password = db.Column(
        db.String(255),
        nullable=False,
    )

    token = db.Column(
        db.String(255),
        nullable=True,
    )

    token_expira = db.Column(
        db.DateTime,
        nullable=True,
    )

    activo = db.Column(
        db.Boolean,
        default=True,
    )

    fecha_creacion = db.Column(
        db.DateTime,
        default=datetime.utcnow,
    )

    playlists = db.relationship(
        "Playlist",
        backref="usuario",
        lazy=True,
    )

    def __repr__(self):
        return f"<Usuario {self.usuario}>"