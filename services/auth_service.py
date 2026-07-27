from extensions import db
from models.usuario import Usuario
from services.token_service import (
    expiracion_token,
    generar_token,
)
from utils.security import verify_password


def autenticar(nombre_usuario, password):
    usuario = Usuario.query.filter_by(
        usuario=nombre_usuario,
        activo=True,
    ).first()

    if usuario is None:
        return None

    if not verify_password(
        password,
        usuario.password,
    ):
        return None

    usuario.token = generar_token()
    usuario.token_expira = expiracion_token()

    db.session.commit()

    return usuario