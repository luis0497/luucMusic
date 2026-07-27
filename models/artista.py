from extensions import db


class Artista(db.Model):
    __tablename__ = "artistas"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    nombre = db.Column(
        db.String(100),
        nullable=False,
    )

    pais = db.Column(
        db.String(60),
        nullable=True,
    )

    genero_principal = db.Column(
        db.String(60),
        nullable=True,
    )

    fecha_nacimiento = db.Column(
        db.Date,
        nullable=True,
    )

    albumes = db.relationship(
        "Album",
        backref="artista",
        lazy=True,
    )

    def __repr__(self):
        return f"<Artista {self.nombre}>"