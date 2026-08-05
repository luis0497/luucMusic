from functools import wraps

from flask import (
    flash,
    redirect,
    session,
    url_for,
)


def role_required(rol_requerido):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            rol_actual = session.get("rol")

            if rol_actual != rol_requerido:
                flash(
                    "No tienes permiso para acceder a esta sección.",
                    "danger",
                )

                if rol_actual == "admin":
                    return redirect(
                        url_for("dashboard.home")
                    )

                if rol_actual == "usuario":
                    return redirect(
                        url_for("catalogo.index")
                    )

                return redirect(
                    url_for("auth.login")
                )

            return func(*args, **kwargs)

        return wrapper

    return decorator