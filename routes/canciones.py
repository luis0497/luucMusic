from datetime import time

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
from models.cancion import Cancion
from models.genero import Genero
from middleware.roles import role_required


canciones_bp = Blueprint(
    "canciones",
    __name__,
    url_prefix="/canciones",
)


def convertir_duracion(valor):
    if not valor:
        return None

    partes = valor.split(":")

    if len(partes) != 2:
        return None

    try:
        minutos = int(partes[0])
        segundos = int(partes[1])

        if minutos < 0 or segundos < 0 or segundos > 59:
            return None

        horas = minutos // 60
        minutos_restantes = minutos % 60

        if horas > 23:
            return None

        return time(
            hour=horas,
            minute=minutos_restantes,
            second=segundos,
        )

    except ValueError:
        return None


def duracion_para_formulario(duracion):
    if duracion is None:
        return ""

    minutos_totales = (
        duracion.hour * 60
        + duracion.minute
    )

    return (
        f"{minutos_totales:02d}:"
        f"{duracion.second:02d}"
    )


@canciones_bp.route("/")
@login_required
@role_required("admin")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    consulta = (
        Cancion.query
        .join(Album)
        .join(Genero)
    )

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Cancion.titulo.ilike(
                    f"%{busqueda}%"
                ),
                Album.titulo.ilike(
                    f"%{busqueda}%"
                ),
                Genero.nombre.ilike(
                    f"%{busqueda}%"
                ),
            )
        )

    canciones = consulta.order_by(
        Cancion.titulo.asc()
    ).all()

    return render_template(
        "canciones/index.html",
        canciones=canciones,
        busqueda=busqueda,
    )


@canciones_bp.route(
    "/nuevo",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def nuevo():
    albumes = Album.query.order_by(
        Album.titulo.asc()
    ).all()

    generos = Genero.query.order_by(
        Genero.nombre.asc()
    ).all()

    if request.method == "POST":
        titulo = request.form.get(
            "titulo",
            "",
        ).strip()

        album_id = request.form.get(
            "album_id",
            "",
        ).strip()

        genero_id = request.form.get(
            "genero_id",
            "",
        ).strip()

        duracion_texto = request.form.get(
            "duracion",
            "",
        ).strip()

        reproducciones_texto = request.form.get(
            "reproducciones",
            "0",
        ).strip()

        favorita = (
            request.form.get("favorita")
            == "on"
        )

        if not titulo or not album_id or not genero_id:
            flash(
                "Título, álbum y género son obligatorios.",
                "warning",
            )

            return render_template(
                "canciones/nuevo.html",
                albumes=albumes,
                generos=generos,
            )

        try:
            album_id_int = int(album_id)
            genero_id_int = int(genero_id)

        except ValueError:
            flash(
                "Álbum o género no válido.",
                "warning",
            )

            return render_template(
                "canciones/nuevo.html",
                albumes=albumes,
                generos=generos,
            )

        album = db.session.get(
            Album,
            album_id_int,
        )

        genero = db.session.get(
            Genero,
            genero_id_int,
        )

        if album is None or genero is None:
            flash(
                "El álbum o género seleccionado no existe.",
                "warning",
            )

            return render_template(
                "canciones/nuevo.html",
                albumes=albumes,
                generos=generos,
            )

        duracion = convertir_duracion(
            duracion_texto
        )

        if duracion_texto and duracion is None:
            flash(
                "La duración debe tener formato MM:SS.",
                "warning",
            )

            return render_template(
                "canciones/nuevo.html",
                albumes=albumes,
                generos=generos,
            )

        try:
            reproducciones = int(
                reproducciones_texto or 0
            )

            if reproducciones < 0:
                raise ValueError

        except ValueError:
            flash(
                "Las reproducciones deben ser un número válido.",
                "warning",
            )

            return render_template(
                "canciones/nuevo.html",
                albumes=albumes,
                generos=generos,
            )

        cancion_existente = Cancion.query.filter(
            db.func.lower(Cancion.titulo)
            == titulo.lower(),
            Cancion.album_id == album.id,
        ).first()

        if cancion_existente:
            flash(
                "Ese álbum ya contiene una canción con ese título.",
                "warning",
            )

            return render_template(
                "canciones/nuevo.html",
                albumes=albumes,
                generos=generos,
            )

        cancion = Cancion(
            titulo=titulo,
            album_id=album.id,
            genero_id=genero.id,
            duracion=duracion,
            reproducciones=reproducciones,
            favorita=favorita,
        )

        try:
            db.session.add(cancion)
            db.session.commit()

            flash(
                "Canción registrada correctamente.",
                "success",
            )

            return redirect(
                url_for("canciones.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible registrar la canción.",
                "danger",
            )

    return render_template(
        "canciones/nuevo.html",
        albumes=albumes,
        generos=generos,
    )


@canciones_bp.route(
    "/editar/<int:cancion_id>",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def editar(cancion_id):
    cancion = Cancion.query.get_or_404(
        cancion_id
    )

    albumes = Album.query.order_by(
        Album.titulo.asc()
    ).all()

    generos = Genero.query.order_by(
        Genero.nombre.asc()
    ).all()

    if request.method == "POST":
        titulo = request.form.get(
            "titulo",
            "",
        ).strip()

        album_id = request.form.get(
            "album_id",
            "",
        ).strip()

        genero_id = request.form.get(
            "genero_id",
            "",
        ).strip()

        duracion_texto = request.form.get(
            "duracion",
            "",
        ).strip()

        reproducciones_texto = request.form.get(
            "reproducciones",
            "0",
        ).strip()

        favorita = (
            request.form.get("favorita")
            == "on"
        )

        if not titulo or not album_id or not genero_id:
            flash(
                "Título, álbum y género son obligatorios.",
                "warning",
            )

            return render_template(
                "canciones/editar.html",
                cancion=cancion,
                albumes=albumes,
                generos=generos,
                duracion_actual=duracion_para_formulario(
                    cancion.duracion
                ),
            )

        try:
            album_id_int = int(album_id)
            genero_id_int = int(genero_id)

        except ValueError:
            flash(
                "Álbum o género no válido.",
                "warning",
            )

            return render_template(
                "canciones/editar.html",
                cancion=cancion,
                albumes=albumes,
                generos=generos,
                duracion_actual=duracion_para_formulario(
                    cancion.duracion
                ),
            )

        album = db.session.get(
            Album,
            album_id_int,
        )

        genero = db.session.get(
            Genero,
            genero_id_int,
        )

        if album is None or genero is None:
            flash(
                "El álbum o género seleccionado no existe.",
                "warning",
            )

            return render_template(
                "canciones/editar.html",
                cancion=cancion,
                albumes=albumes,
                generos=generos,
                duracion_actual=duracion_para_formulario(
                    cancion.duracion
                ),
            )

        duracion = convertir_duracion(
            duracion_texto
        )

        if duracion_texto and duracion is None:
            flash(
                "La duración debe tener formato MM:SS.",
                "warning",
            )

            return render_template(
                "canciones/editar.html",
                cancion=cancion,
                albumes=albumes,
                generos=generos,
                duracion_actual=duracion_para_formulario(
                    cancion.duracion
                ),
            )

        try:
            reproducciones = int(
                reproducciones_texto or 0
            )

            if reproducciones < 0:
                raise ValueError

        except ValueError:
            flash(
                "Las reproducciones deben ser un número válido.",
                "warning",
            )

            return render_template(
                "canciones/editar.html",
                cancion=cancion,
                albumes=albumes,
                generos=generos,
                duracion_actual=duracion_para_formulario(
                    cancion.duracion
                ),
            )

        cancion_existente = Cancion.query.filter(
            db.func.lower(Cancion.titulo)
            == titulo.lower(),
            Cancion.album_id == album.id,
            Cancion.id != cancion.id,
        ).first()

        if cancion_existente:
            flash(
                "Ese álbum ya contiene otra canción con ese título.",
                "warning",
            )

            return render_template(
                "canciones/editar.html",
                cancion=cancion,
                albumes=albumes,
                generos=generos,
                duracion_actual=duracion_para_formulario(
                    cancion.duracion
                ),
            )

        cancion.titulo = titulo
        cancion.album_id = album.id
        cancion.genero_id = genero.id
        cancion.duracion = duracion
        cancion.reproducciones = reproducciones
        cancion.favorita = favorita

        try:
            db.session.commit()

            flash(
                "Canción actualizada correctamente.",
                "success",
            )

            return redirect(
                url_for("canciones.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar la canción.",
                "danger",
            )

    return render_template(
        "canciones/editar.html",
        cancion=cancion,
        albumes=albumes,
        generos=generos,
        duracion_actual=duracion_para_formulario(
            cancion.duracion
        ),
    )


@canciones_bp.route(
    "/eliminar/<int:cancion_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def eliminar(cancion_id):
    cancion = Cancion.query.get_or_404(
        cancion_id
    )

    try:
        db.session.delete(cancion)
        db.session.commit()

        flash(
            "Canción eliminada correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible eliminar la canción. "
            "Puede estar asociada a una playlist.",
            "danger",
        )

    return redirect(
        url_for("canciones.index")
    )