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
from models.album import Album
from models.artista import Artista
from middleware.roles import role_required


albumes_bp = Blueprint(
    "albumes",
    __name__,
    url_prefix="/albumes",
)


@albumes_bp.route("/")
@login_required
@role_required("admin")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    consulta = Album.query.join(Artista)

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Album.titulo.ilike(
                    f"%{busqueda}%"
                ),
                Artista.nombre.ilike(
                    f"%{busqueda}%"
                ),
            )
        )

    albumes = consulta.order_by(
        Album.titulo.asc()
    ).all()

    return render_template(
        "albumes/index.html",
        albumes=albumes,
        busqueda=busqueda,
    )


@albumes_bp.route(
    "/nuevo",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def nuevo():
    artistas = Artista.query.order_by(
        Artista.nombre.asc()
    ).all()

    if request.method == "POST":
        titulo = request.form.get(
            "titulo",
            "",
        ).strip()

        artista_id = request.form.get(
            "artista_id",
            "",
        ).strip()

        anio_texto = request.form.get(
            "anio",
            "",
        ).strip()

        portada = request.form.get(
            "portada",
            "",
        ).strip()

        if not titulo or not artista_id:
            flash(
                "El título y el artista son obligatorios.",
                "warning",
            )

            return render_template(
                "albumes/nuevo.html",
                artistas=artistas,
            )

        artista = db.session.get(
            Artista,
            int(artista_id),
        )

        if artista is None:
            flash(
                "El artista seleccionado no existe.",
                "warning",
            )

            return render_template(
                "albumes/nuevo.html",
                artistas=artistas,
            )

        anio = None

        if anio_texto:
            try:
                anio = int(anio_texto)

                if anio < 1900 or anio > 2100:
                    raise ValueError

            except ValueError:
                flash(
                    "El año debe estar entre 1900 y 2100.",
                    "warning",
                )

                return render_template(
                    "albumes/nuevo.html",
                    artistas=artistas,
                )

        album_existente = Album.query.filter(
            db.func.lower(Album.titulo)
            == titulo.lower(),
            Album.artista_id == artista.id,
        ).first()

        if album_existente:
            flash(
                "Este artista ya tiene un álbum con ese título.",
                "warning",
            )

            return render_template(
                "albumes/nuevo.html",
                artistas=artistas,
            )

        album = Album(
            titulo=titulo,
            artista_id=artista.id,
            anio=anio,
            portada=portada or None,
        )

        try:
            db.session.add(album)
            db.session.commit()

            flash(
                "Álbum registrado correctamente.",
                "success",
            )

            return redirect(
                url_for("albumes.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible registrar el álbum.",
                "danger",
            )

    return render_template(
        "albumes/nuevo.html",
        artistas=artistas,
    )


@albumes_bp.route(
    "/editar/<int:album_id>",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def editar(album_id):
    album = Album.query.get_or_404(
        album_id
    )

    artistas = Artista.query.order_by(
        Artista.nombre.asc()
    ).all()

    if request.method == "POST":
        titulo = request.form.get(
            "titulo",
            "",
        ).strip()

        artista_id = request.form.get(
            "artista_id",
            "",
        ).strip()

        anio_texto = request.form.get(
            "anio",
            "",
        ).strip()

        portada = request.form.get(
            "portada",
            "",
        ).strip()

        if not titulo or not artista_id:
            flash(
                "El título y el artista son obligatorios.",
                "warning",
            )

            return render_template(
                "albumes/editar.html",
                album=album,
                artistas=artistas,
            )

        artista = db.session.get(
            Artista,
            int(artista_id),
        )

        if artista is None:
            flash(
                "El artista seleccionado no existe.",
                "warning",
            )

            return render_template(
                "albumes/editar.html",
                album=album,
                artistas=artistas,
            )

        anio = None

        if anio_texto:
            try:
                anio = int(anio_texto)

                if anio < 1900 or anio > 2100:
                    raise ValueError

            except ValueError:
                flash(
                    "El año debe estar entre 1900 y 2100.",
                    "warning",
                )

                return render_template(
                    "albumes/editar.html",
                    album=album,
                    artistas=artistas,
                )

        album_existente = Album.query.filter(
            db.func.lower(Album.titulo)
            == titulo.lower(),
            Album.artista_id == artista.id,
            Album.id != album.id,
        ).first()

        if album_existente:
            flash(
                "Este artista ya tiene otro álbum con ese título.",
                "warning",
            )

            return render_template(
                "albumes/editar.html",
                album=album,
                artistas=artistas,
            )

        album.titulo = titulo
        album.artista_id = artista.id
        album.anio = anio
        album.portada = portada or None

        try:
            db.session.commit()

            flash(
                "Álbum actualizado correctamente.",
                "success",
            )

            return redirect(
                url_for("albumes.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar el álbum.",
                "danger",
            )

    return render_template(
        "albumes/editar.html",
        album=album,
        artistas=artistas,
    )


@albumes_bp.route(
    "/eliminar/<int:album_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def eliminar(album_id):
    album = Album.query.get_or_404(
        album_id
    )

    if album.canciones:
        flash(
            "No puedes eliminar este álbum porque "
            "tiene canciones asociadas.",
            "warning",
        )

        return redirect(
            url_for("albumes.index")
        )

    try:
        db.session.delete(album)
        db.session.commit()

        flash(
            "Álbum eliminado correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible eliminar el álbum.",
            "danger",
        )

    return redirect(
        url_for("albumes.index")
    )