from datetime import datetime

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from extensions import db
from middleware.auth import login_required
from middleware.roles import role_required
from models.artista import Artista
from utils.uploads import (
    IMAGENES_PERMITIDAS,
    guardar_archivo,
)


artistas_bp = Blueprint(
    "artistas",
    __name__,
    url_prefix="/artistas",
)


# ==========================================
# LISTADO DE ARTISTAS
# ==========================================

@artistas_bp.route("/")
@login_required
@role_required("admin")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    consulta = Artista.query

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Artista.nombre.ilike(
                    f"%{busqueda}%"
                ),
                Artista.pais.ilike(
                    f"%{busqueda}%"
                ),
                Artista.genero_principal.ilike(
                    f"%{busqueda}%"
                ),
            )
        )

    artistas = consulta.order_by(
        Artista.nombre.asc()
    ).all()

    return render_template(
        "artistas/index.html",
        artistas=artistas,
        busqueda=busqueda,
    )


# ==========================================
# NUEVO ARTISTA
# ==========================================

@artistas_bp.route(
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

        pais = request.form.get(
            "pais",
            "",
        ).strip()

        genero_principal = request.form.get(
            "genero_principal",
            "",
        ).strip()

        fecha_texto = request.form.get(
            "fecha_nacimiento",
            "",
        ).strip()

        # --------------------------
        # VALIDAR NOMBRE
        # --------------------------

        if not nombre:
            flash(
                "El nombre del artista es obligatorio.",
                "warning",
            )

            return render_template(
                "artistas/nuevo.html"
            )

        # --------------------------
        # VALIDAR DUPLICADOS
        # --------------------------

        artista_existente = Artista.query.filter(
            db.func.lower(Artista.nombre)
            == nombre.lower()
        ).first()

        if artista_existente:
            flash(
                "Ya existe un artista con ese nombre.",
                "warning",
            )

            return render_template(
                "artistas/nuevo.html"
            )

        # --------------------------
        # VALIDAR FECHA
        # --------------------------

        fecha_nacimiento = None

        if fecha_texto:
            try:
                fecha_nacimiento = datetime.strptime(
                    fecha_texto,
                    "%Y-%m-%d",
                ).date()

            except ValueError:
                flash(
                    "La fecha ingresada no es válida.",
                    "warning",
                )

                return render_template(
                    "artistas/nuevo.html"
                )

        # --------------------------
        # PROCESAR IMAGEN
        # --------------------------

        imagen = request.files.get(
            "imagen"
        )

        nombre_imagen = None

        if imagen and imagen.filename:
            try:
                nombre_imagen = guardar_archivo(
                    imagen,
                    current_app.config[
                        "UPLOAD_FOLDER_ARTISTAS"
                    ],
                    IMAGENES_PERMITIDAS,
                )

            except ValueError as error:
                flash(
                    str(error),
                    "warning",
                )

                return render_template(
                    "artistas/nuevo.html"
                )

        # --------------------------
        # CREAR ARTISTA
        # --------------------------

        artista = Artista(
            nombre=nombre,
            pais=pais or None,
            genero_principal=genero_principal or None,
            fecha_nacimiento=fecha_nacimiento,
            imagen=nombre_imagen,
        )

        try:
            db.session.add(
                artista
            )

            db.session.commit()

            flash(
                "Artista registrado correctamente.",
                "success",
            )

            return redirect(
                url_for(
                    "artistas.index"
                )
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible registrar el artista.",
                "danger",
            )

    return render_template(
        "artistas/nuevo.html"
    )


# ==========================================
# EDITAR ARTISTA
# ==========================================

@artistas_bp.route(
    "/editar/<int:artista_id>",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def editar(artista_id):
    artista = Artista.query.get_or_404(
        artista_id
    )

    if request.method == "POST":
        nombre = request.form.get(
            "nombre",
            "",
        ).strip()

        pais = request.form.get(
            "pais",
            "",
        ).strip()

        genero_principal = request.form.get(
            "genero_principal",
            "",
        ).strip()

        fecha_texto = request.form.get(
            "fecha_nacimiento",
            "",
        ).strip()

        # --------------------------
        # VALIDAR NOMBRE
        # --------------------------

        if not nombre:
            flash(
                "El nombre del artista es obligatorio.",
                "warning",
            )

            return render_template(
                "artistas/editar.html",
                artista=artista,
            )

        # --------------------------
        # VALIDAR DUPLICADOS
        # --------------------------

        artista_existente = Artista.query.filter(
            db.func.lower(Artista.nombre)
            == nombre.lower(),
            Artista.id != artista.id,
        ).first()

        if artista_existente:
            flash(
                "Ya existe otro artista con ese nombre.",
                "warning",
            )

            return render_template(
                "artistas/editar.html",
                artista=artista,
            )

        # --------------------------
        # VALIDAR FECHA
        # --------------------------

        fecha_nacimiento = None

        if fecha_texto:
            try:
                fecha_nacimiento = datetime.strptime(
                    fecha_texto,
                    "%Y-%m-%d",
                ).date()

            except ValueError:
                flash(
                    "La fecha ingresada no es válida.",
                    "warning",
                )

                return render_template(
                    "artistas/editar.html",
                    artista=artista,
                )

        # --------------------------
        # PROCESAR NUEVA IMAGEN
        # --------------------------

        imagen = request.files.get(
            "imagen"
        )

        if imagen and imagen.filename:
            try:
                nombre_imagen = guardar_archivo(
                    imagen,
                    current_app.config[
                        "UPLOAD_FOLDER_ARTISTAS"
                    ],
                    IMAGENES_PERMITIDAS,
                )

                artista.imagen = (
                    nombre_imagen
                )

            except ValueError as error:
                flash(
                    str(error),
                    "warning",
                )

                return render_template(
                    "artistas/editar.html",
                    artista=artista,
                )

        # --------------------------
        # ACTUALIZAR ARTISTA
        # --------------------------

        artista.nombre = nombre

        artista.pais = (
            pais or None
        )

        artista.genero_principal = (
            genero_principal or None
        )

        artista.fecha_nacimiento = (
            fecha_nacimiento
        )

        try:
            db.session.commit()

            flash(
                "Artista actualizado correctamente.",
                "success",
            )

            return redirect(
                url_for(
                    "artistas.index"
                )
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar el artista.",
                "danger",
            )

    return render_template(
        "artistas/editar.html",
        artista=artista,
    )


# ==========================================
# ELIMINAR ARTISTA
# ==========================================

@artistas_bp.route(
    "/eliminar/<int:artista_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def eliminar(artista_id):
    artista = Artista.query.get_or_404(
        artista_id
    )

    if artista.albumes:
        flash(
            "No puedes eliminar este artista porque "
            "tiene álbumes asociados.",
            "warning",
        )

        return redirect(
            url_for(
                "artistas.index"
            )
        )

    try:
        db.session.delete(
            artista
        )

        db.session.commit()

        flash(
            "Artista eliminado correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible eliminar el artista.",
            "danger",
        )

    return redirect(
        url_for(
            "artistas.index"
        )
    )