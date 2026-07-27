from extensions import db


class Genero(db.Model):
    __tablename__ = "generos"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    nombre = db.Column(
        db.String(50),
        nullable=False,
        unique=True,
    )

    descripcion = db.Column(
        db.Text,
        nullable=True,
    )

    canciones = db.relationship(
        "Cancion",
        backref="genero",
        lazy=True,
    )

    def __repr__(self):
        return f"<Genero {self.nombre}>"