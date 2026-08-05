from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from extensions import db
from middleware.auth import login_required
from models.configuracion import Configuracion
from middleware.roles import role_required


configuracion_bp = Blueprint(
    "configuracion",
    __name__,
    url_prefix="/configuracion",
)


@configuracion_bp.route(
    "/",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def index():
    configuracion = Configuracion.query.first()

    if configuracion is None:
        configuracion = Configuracion(
            token_minutos=30
        )

        try:
            db.session.add(configuracion)
            db.session.commit()

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible crear la configuración inicial.",
                "danger",
            )

            return render_template(
                "configuracion/index.html",
                configuracion=None,
            )

    if request.method == "POST":
        token_minutos_texto = request.form.get(
            "token_minutos",
            "",
        ).strip()

        try:
            token_minutos = int(
                token_minutos_texto
            )

            if token_minutos < 5:
                raise ValueError

            if token_minutos > 1440:
                raise ValueError

        except ValueError:
            flash(
                "La duración del token debe estar "
                "entre 5 y 1440 minutos.",
                "warning",
            )

            return render_template(
                "configuracion/index.html",
                configuracion=configuracion,
            )

        configuracion.token_minutos = (
            token_minutos
        )

        try:
            db.session.commit()

            flash(
                "Configuración actualizada correctamente.",
                "success",
            )

            return redirect(
                url_for("configuracion.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar la configuración.",
                "danger",
            )

    return render_template(
        "configuracion/index.html",
        configuracion=configuracion,
    )