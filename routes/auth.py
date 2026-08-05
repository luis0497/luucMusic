from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from extensions import db
from models.usuario import Usuario
from services.auth_service import autenticar


auth_bp = Blueprint(
    "auth",
    __name__,
)


@auth_bp.route("/")
def inicio():
    if session.get("token"):
        return redirect(url_for("dashboard.home"))

    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("token"):
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        nombre_usuario = request.form.get(
            "usuario",
            "",
        ).strip()

        password = request.form.get(
            "password",
            "",
        )

        if not nombre_usuario or not password:
            flash(
                "Completa todos los campos.",
                "warning",
            )
            return render_template("login.html")

        usuario = autenticar(
            nombre_usuario,
            password,
        )

        if usuario:
            session.clear()
            session["usuario_id"] = usuario.id
            session["usuario"] = usuario.usuario
            session["nombre"] = usuario.nombre
            session["token"] = usuario.token
            session["rol"] = usuario.rol

            flash(
                f"Bienvenido, {usuario.nombre}.",
                "success",
            )

            if usuario.rol == "admin":
                return redirect(
                    url_for("dashboard.home")
                )

            return redirect(
                url_for("catalogo.index")
            )

        flash(
            "Usuario o contraseña incorrectos.",
            "danger",
        )

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    usuario_id = session.get("usuario_id")

    if usuario_id:
        usuario = db.session.get(
            Usuario,
            usuario_id,
        )

        if usuario:
            usuario.token = None
            usuario.token_expira = None

            try:
                db.session.commit()
            except Exception:
                db.session.rollback()

    session.clear()

    flash(
        "Has cerrado sesión correctamente.",
        "success",
    )

    return redirect(
        url_for("auth.login")
    )   