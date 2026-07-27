from extensions import db


class Configuracion(db.Model):
    __tablename__ = "configuracion"

    id = db.Column(
        db.Integer,
        primary_key=True,
    )

    token_minutos = db.Column(
        db.Integer,
        nullable=False,
        default=30,
    )

    def __repr__(self):
        return (
            f"<Configuracion token_minutos="
            f"{self.token_minutos}>"
        )