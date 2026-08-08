from extensions import db


class Cancion(db.Model):
    __tablename__ = "canciones"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    album_id = db.Column(
        db.Integer,
        db.ForeignKey("albumes.id"),
        nullable=False,
    )

    genero_id = db.Column(
        db.Integer,
        db.ForeignKey("generos.id"),
        nullable=False,
    )

    titulo = db.Column(
        db.String(120),
        nullable=False,
    )

    duracion = db.Column(
        db.Time,
        nullable=True,
    )

    reproducciones = db.Column(
        db.Integer,
        default=0,
    )

    favorita = db.Column(
        db.Boolean,
        default=False,
    )

    imagen = db.Column(
        db.String(255),
        nullable=True,
    )

    audio = db.Column(
        db.String(255),
        nullable=True,
    )

    def __repr__(self):
        return f"<Cancion {self.titulo}>"