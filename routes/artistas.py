from datetime import datetime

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
from models.artista import Artista
from middleware.roles import role_required


artistas_bp = Blueprint(
    "artistas",
    __name__,
    url_prefix="/artistas",
)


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

        if not nombre:
            flash(
                "El nombre del artista es obligatorio.",
                "warning",
            )

            return render_template(
                "artistas/nuevo.html"
            )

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

        artista = Artista(
            nombre=nombre,
            pais=pais or None,
            genero_principal=genero_principal or None,
            fecha_nacimiento=fecha_nacimiento,
        )

        try:
            db.session.add(artista)
            db.session.commit()

            flash(
                "Artista registrado correctamente.",
                "success",
            )

            return redirect(
                url_for("artistas.index")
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

        if not nombre:
            flash(
                "El nombre del artista es obligatorio.",
                "warning",
            )

            return render_template(
                "artistas/editar.html",
                artista=artista,
            )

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

        artista.nombre = nombre
        artista.pais = pais or None
        artista.genero_principal = (
            genero_principal or None
        )
        artista.fecha_nacimiento = fecha_nacimiento

        try:
            db.session.commit()

            flash(
                "Artista actualizado correctamente.",
                "success",
            )

            return redirect(
                url_for("artistas.index")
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
            url_for("artistas.index")
        )

    try:
        db.session.delete(artista)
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
        url_for("artistas.index")
    )