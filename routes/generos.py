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
from models.genero import Genero
from middleware.roles import role_required


generos_bp = Blueprint(
    "generos",
    __name__,
    url_prefix="/generos",
)


@generos_bp.route("/")
@login_required
@role_required("admin")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    consulta = Genero.query

    if busqueda:
        consulta = consulta.filter(
            Genero.nombre.ilike(
                f"%{busqueda}%"
            )
        )

    generos = consulta.order_by(
        Genero.nombre.asc()
    ).all()

    return render_template(
        "generos/index.html",
        generos=generos,
        busqueda=busqueda,
    )


@generos_bp.route(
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

        descripcion = request.form.get(
            "descripcion",
            "",
        ).strip()

        if not nombre:
            flash(
                "El nombre del género es obligatorio.",
                "warning",
            )

            return render_template(
                "generos/nuevo.html"
            )

        genero_existente = Genero.query.filter(
            db.func.lower(Genero.nombre)
            == nombre.lower()
        ).first()

        if genero_existente:
            flash(
                "Ya existe un género con ese nombre.",
                "warning",
            )

            return render_template(
                "generos/nuevo.html"
            )

        genero = Genero(
            nombre=nombre,
            descripcion=descripcion or None,
        )

        try:
            db.session.add(genero)
            db.session.commit()

            flash(
                "Género registrado correctamente.",
                "success",
            )

            return redirect(
                url_for("generos.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible registrar el género.",
                "danger",
            )

    return render_template(
        "generos/nuevo.html"
    )


@generos_bp.route(
    "/editar/<int:genero_id>",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def editar(genero_id):
    genero = Genero.query.get_or_404(
        genero_id
    )

    if request.method == "POST":
        nombre = request.form.get(
            "nombre",
            "",
        ).strip()

        descripcion = request.form.get(
            "descripcion",
            "",
        ).strip()

        if not nombre:
            flash(
                "El nombre del género es obligatorio.",
                "warning",
            )

            return render_template(
                "generos/editar.html",
                genero=genero,
            )

        genero_existente = Genero.query.filter(
            db.func.lower(Genero.nombre)
            == nombre.lower(),
            Genero.id != genero.id,
        ).first()

        if genero_existente:
            flash(
                "Ya existe otro género con ese nombre.",
                "warning",
            )

            return render_template(
                "generos/editar.html",
                genero=genero,
            )

        genero.nombre = nombre
        genero.descripcion = descripcion or None

        try:
            db.session.commit()

            flash(
                "Género actualizado correctamente.",
                "success",
            )

            return redirect(
                url_for("generos.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar el género.",
                "danger",
            )

    return render_template(
        "generos/editar.html",
        genero=genero,
    )


@generos_bp.route(
    "/eliminar/<int:genero_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def eliminar(genero_id):
    genero = Genero.query.get_or_404(
        genero_id
    )

    if genero.canciones:
        flash(
            "No puedes eliminar este género porque "
            "tiene canciones asociadas.",
            "warning",
        )

        return redirect(
            url_for("generos.index")
        )

    try:
        db.session.delete(genero)
        db.session.commit()

        flash(
            "Género eliminado correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible eliminar el género.",
            "danger",
        )

    return redirect(
        url_for("generos.index")
    )