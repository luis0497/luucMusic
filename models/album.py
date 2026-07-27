from extensions import db


class Album(db.Model):
    __tablename__ = "albumes"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    artista_id = db.Column(
        db.Integer,
        db.ForeignKey("artistas.id"),
        nullable=False,
    )

    titulo = db.Column(
        db.String(100),
        nullable=False,
    )

    anio = db.Column(
        db.Integer,
        nullable=True,
    )

    portada = db.Column(
        db.String(255),
        nullable=True,
    )

    canciones = db.relationship(
        "Cancion",
        backref="album",
        lazy=True,
    )

    def __repr__(self):
        return f"<Album {self.titulo}>"