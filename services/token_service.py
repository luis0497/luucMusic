import secrets

from datetime import datetime
from datetime import timedelta

from config import Config


def generar_token():
    return secrets.token_hex(32)


def obtener_token_minutos():
    try:
        from models.configuracion import Configuracion

        configuracion = Configuracion.query.first()

        if configuracion:
            return configuracion.token_minutos

    except Exception:
        pass

    return Config.TOKEN_MINUTES


def expiracion_token():
    minutos = obtener_token_minutos()

    return datetime.utcnow() + timedelta(
        minutes=minutos
    )


def token_valido(usuario):
    if not usuario.token:
        return False

    if usuario.token_expira is None:
        return False

    return datetime.utcnow() < usuario.token_expira