from functools import wraps

from flask import flash, redirect, session, url_for

from models.usuario import Usuario
from services.token_service import token_valido


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        token = session.get("token")

        if not token:
            flash(
                "Debes iniciar sesión para acceder.",
                "warning",
            )
            return redirect(url_for("auth.login"))

        usuario = Usuario.query.filter_by(
            token=token,
            activo=True,
        ).first()

        if usuario is None:
            session.clear()

            flash(
                "La sesión no es válida.",
                "warning",
            )
            return redirect(url_for("auth.login"))

        if not token_valido(usuario):
            usuario.token = None
            usuario.token_expira = None

            from extensions import db

            db.session.commit()
            session.clear()

            flash(
                "Tu sesión expiró. Inicia sesión nuevamente.",
                "warning",
            )
            return redirect(url_for("auth.login"))

        return func(*args, **kwargs)

    return wrapper