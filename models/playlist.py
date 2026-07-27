from extensions import db


playlist_canciones = db.Table(
    "playlist_canciones",

    db.Column(
        "playlist_id",
        db.Integer,
        db.ForeignKey("playlists.id"),
        primary_key=True,
    ),

    db.Column(
        "cancion_id",
        db.Integer,
        db.ForeignKey("canciones.id"),
        primary_key=True,
    ),
)


class Playlist(db.Model):
    __tablename__ = "playlists"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id"),
        nullable=False,
    )

    nombre = db.Column(
        db.String(100),
        nullable=False,
    )

    descripcion = db.Column(
        db.Text,
        nullable=True,
    )

    publica = db.Column(
        db.Boolean,
        default=False,
    )

    fecha_creacion = db.Column(
        db.DateTime,
        server_default=db.func.now(),
    )

    canciones = db.relationship(
        "Cancion",
        secondary=playlist_canciones,
        backref=db.backref(
            "playlists",
            lazy=True,
        ),
        lazy="select",
    )

    def __repr__(self):
        return f"<Playlist {self.nombre}>"