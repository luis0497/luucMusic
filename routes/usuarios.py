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
from middleware.auth import login_required
from models.usuario import Usuario
from utils.security import hash_password
from middleware.roles import role_required


usuarios_bp = Blueprint(
    "usuarios",
    __name__,
    url_prefix="/usuarios",
)


@usuarios_bp.route("/")
@login_required
@role_required("admin")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    consulta = Usuario.query

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Usuario.nombre.ilike(
                    f"%{busqueda}%"
                ),
                Usuario.usuario.ilike(
                    f"%{busqueda}%"
                ),
                Usuario.correo.ilike(
                    f"%{busqueda}%"
                ),
            )
        )

    usuarios = consulta.order_by(
        Usuario.nombre.asc()
    ).all()

    return render_template(
        "usuarios/index.html",
        usuarios=usuarios,
        busqueda=busqueda,
    )


@usuarios_bp.route(
    "/nuevo",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def nuevo():
    if request.method == "POST":
        nombre = request.form.get(
            "nombre",
            "",
        ).strip()

        nombre_usuario = request.form.get(
            "usuario",
            "",
        ).strip()

        correo = request.form.get(
            "correo",
            "",
        ).strip().lower()
        rol = request.form.get(
            "rol",
            "usuario",
        ).strip()

        if rol not in ["admin", "usuario"]:
            rol = "usuario"

        password = request.form.get(
            "password",
            "",
        )

        confirmar_password = request.form.get(
            "confirmar_password",
            "",
        )

        activo = (
            request.form.get("activo")
            == "on"
        )
        rol = request.form.get(
            "rol",
            "usuario",
        ).strip()

        if rol not in ["admin", "usuario"]:
            rol = "usuario"

        if not nombre or not nombre_usuario or not correo:
            flash(
                "Nombre, usuario y correo son obligatorios.",
                "warning",
            )

            return render_template(
                "usuarios/nuevo.html"
            )

        if len(password) < 6:
            flash(
                "La contraseña debe tener al menos 6 caracteres.",
                "warning",
            )

            return render_template(
                "usuarios/nuevo.html"
            )

        if password != confirmar_password:
            flash(
                "Las contraseñas no coinciden.",
                "warning",
            )

            return render_template(
                "usuarios/nuevo.html"
            )

        usuario_existente = Usuario.query.filter(
            db.or_(
                db.func.lower(Usuario.usuario)
                == nombre_usuario.lower(),

                db.func.lower(Usuario.correo)
                == correo.lower(),
            )
        ).first()

        if usuario_existente:
            flash(
                "El usuario o correo ya está registrado.",
                "warning",
            )

            return render_template(
                "usuarios/nuevo.html"
            )

        usuario = Usuario(
            nombre=nombre,
            usuario=nombre_usuario,
            correo=correo,
            password=hash_password(password),
            activo=activo,
            rol=rol,
        )

        try:
            db.session.add(usuario)
            db.session.commit()

            flash(
                "Usuario registrado correctamente.",
                "success",
            )

            return redirect(
                url_for("usuarios.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible registrar el usuario.",
                "danger",
            )

    return render_template(
        "usuarios/nuevo.html"
    )


@usuarios_bp.route(
    "/editar/<int:usuario_id>",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def editar(usuario_id):
    usuario = Usuario.query.get_or_404(
        usuario_id
    )

    if request.method == "POST":
        nombre = request.form.get(
            "nombre",
            "",
        ).strip()

        nombre_usuario = request.form.get(
            "usuario",
            "",
        ).strip()

        correo = request.form.get(
            "correo",
            "",
        ).strip().lower()

        password = request.form.get(
            "password",
            "",
        )

        confirmar_password = request.form.get(
            "confirmar_password",
            "",
        )

        activo = (
            request.form.get("activo")
            == "on"
        )

        if not nombre or not nombre_usuario or not correo:
            flash(
                "Nombre, usuario y correo son obligatorios.",
                "warning",
            )

            return render_template(
                "usuarios/editar.html",
                usuario_editar=usuario,
            )

        usuario_existente = Usuario.query.filter(
            db.or_(
                db.func.lower(Usuario.usuario)
                == nombre_usuario.lower(),

                db.func.lower(Usuario.correo)
                == correo.lower(),
            ),
            Usuario.id != usuario.id,
        ).first()

        if usuario_existente:
            flash(
                "El usuario o correo pertenece a otro registro.",
                "warning",
            )

            return render_template(
                "usuarios/editar.html",
                usuario_editar=usuario,
            )

        usuario_sesion_id = session.get(
            "usuario_id"
        )

        if usuario.id == usuario_sesion_id and not activo:
            flash(
                "No puedes desactivar tu propio usuario.",
                "warning",
            )

            return render_template(
                "usuarios/editar.html",
                usuario_editar=usuario,
            )

        if password:
            if len(password) < 6:
                flash(
                    "La nueva contraseña debe tener al menos 6 caracteres.",
                    "warning",
                )

                return render_template(
                    "usuarios/editar.html",
                    usuario_editar=usuario,
                )

            if password != confirmar_password:
                flash(
                    "Las contraseñas no coinciden.",
                    "warning",
                )

                return render_template(
                    "usuarios/editar.html",
                    usuario_editar=usuario,
                )

            usuario.password = hash_password(
                password
            )

            usuario.token = None
            usuario.token_expira = None

        usuario.nombre = nombre
        usuario.usuario = nombre_usuario
        usuario.correo = correo
        usuario.activo = activo

        try:
            db.session.commit()

            if usuario.id == usuario_sesion_id:
                session["nombre"] = usuario.nombre
                session["usuario"] = usuario.usuario

            flash(
                "Usuario actualizado correctamente.",
                "success",
            )

            return redirect(
                url_for("usuarios.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar el usuario.",
                "danger",
            )

    return render_template(
        "usuarios/editar.html",
        usuario_editar=usuario,
    )


@usuarios_bp.route(
    "/cambiar-estado/<int:usuario_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def cambiar_estado(usuario_id):
    usuario = Usuario.query.get_or_404(
        usuario_id
    )

    usuario_sesion_id = session.get(
        "usuario_id"
    )

    if usuario.id == usuario_sesion_id:
        flash(
            "No puedes desactivar tu propia cuenta.",
            "warning",
        )

        return redirect(
            url_for("usuarios.index")
        )

    usuario.activo = not usuario.activo

    if not usuario.activo:
        usuario.token = None
        usuario.token_expira = None

    try:
        db.session.commit()

        estado = (
            "activado"
            if usuario.activo
            else "desactivado"
        )

        flash(
            f"Usuario {estado} correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible cambiar el estado.",
            "danger",
        )

    return redirect(
        url_for("usuarios.index")
    )


@usuarios_bp.route(
    "/eliminar/<int:usuario_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def eliminar(usuario_id):
    usuario = Usuario.query.get_or_404(
        usuario_id
    )

    usuario_sesion_id = session.get(
        "usuario_id"
    )

    if usuario.id == usuario_sesion_id:
        flash(
            "No puedes eliminar tu propio usuario.",
            "warning",
        )

        return redirect(
            url_for("usuarios.index")
        )

    if usuario.playlists:
        flash(
            "No puedes eliminar este usuario porque tiene playlists asociadas. "
            "Puedes desactivarlo.",
            "warning",
        )

        return redirect(
            url_for("usuarios.index")
        )

    try:
        db.session.delete(usuario)
        db.session.commit()

        flash(
            "Usuario eliminado correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible eliminar el usuario.",
            "danger",
        )

    return redirect(
        url_for("usuarios.index")
    )