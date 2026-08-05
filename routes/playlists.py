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
from models.cancion import Cancion
from models.playlist import Playlist
from models.usuario import Usuario
from middleware.roles import role_required


playlists_bp = Blueprint(
    "playlists",
    __name__,
    url_prefix="/playlists",
)


@playlists_bp.route("/")
@login_required
@role_required("admin")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    consulta = Playlist.query.join(Usuario)

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Playlist.nombre.ilike(
                    f"%{busqueda}%"
                ),
                Usuario.nombre.ilike(
                    f"%{busqueda}%"
                ),
                Usuario.usuario.ilike(
                    f"%{busqueda}%"
                ),
            )
        )

    playlists = consulta.order_by(
        Playlist.fecha_creacion.desc()
    ).all()

    return render_template(
        "playlists/index.html",
        playlists=playlists,
        busqueda=busqueda,
    )


@playlists_bp.route(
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

        publica = (
            request.form.get("publica")
            == "on"
        )

        if not nombre:
            flash(
                "El nombre de la playlist es obligatorio.",
                "warning",
            )

            return render_template(
                "playlists/nuevo.html"
            )

        usuario_id = session.get(
            "usuario_id"
        )

        usuario = db.session.get(
            Usuario,
            usuario_id,
        )

        if usuario is None:
            session.clear()

            flash(
                "No fue posible identificar al usuario.",
                "danger",
            )

            return redirect(
                url_for("auth.login")
            )

        playlist_existente = Playlist.query.filter(
            db.func.lower(Playlist.nombre)
            == nombre.lower(),
            Playlist.usuario_id == usuario.id,
        ).first()

        if playlist_existente:
            flash(
                "Ya tienes una playlist con ese nombre.",
                "warning",
            )

            return render_template(
                "playlists/nuevo.html"
            )

        playlist = Playlist(
            nombre=nombre,
            descripcion=descripcion or None,
            publica=publica,
            usuario_id=usuario.id,
        )

        try:
            db.session.add(playlist)
            db.session.commit()

            flash(
                "Playlist creada correctamente.",
                "success",
            )

            return redirect(
                url_for(
                    "playlists.detalle",
                    playlist_id=playlist.id,
                )
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible crear la playlist.",
                "danger",
            )

    return render_template(
        "playlists/nuevo.html"
    )


@playlists_bp.route(
    "/<int:playlist_id>",
)
@login_required
@role_required("admin")
def detalle(playlist_id):
    playlist = Playlist.query.get_or_404(
        playlist_id
    )

    canciones_disponibles = (
        Cancion.query
        .order_by(Cancion.titulo.asc())
        .all()
    )

    ids_agregados = {
        cancion.id
        for cancion in playlist.canciones
    }

    return render_template(
        "playlists/detalle.html",
        playlist=playlist,
        canciones_disponibles=canciones_disponibles,
        ids_agregados=ids_agregados,
    )


@playlists_bp.route(
    "/editar/<int:playlist_id>",
    methods=["GET", "POST"],
)
@login_required
@role_required("admin")
def editar(playlist_id):
    playlist = Playlist.query.get_or_404(
        playlist_id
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

        publica = (
            request.form.get("publica")
            == "on"
        )

        if not nombre:
            flash(
                "El nombre de la playlist es obligatorio.",
                "warning",
            )

            return render_template(
                "playlists/editar.html",
                playlist=playlist,
            )

        playlist_existente = Playlist.query.filter(
            db.func.lower(Playlist.nombre)
            == nombre.lower(),
            Playlist.usuario_id
            == playlist.usuario_id,
            Playlist.id != playlist.id,
        ).first()

        if playlist_existente:
            flash(
                "El usuario ya tiene otra playlist "
                "con ese nombre.",
                "warning",
            )

            return render_template(
                "playlists/editar.html",
                playlist=playlist,
            )

        playlist.nombre = nombre
        playlist.descripcion = (
            descripcion or None
        )
        playlist.publica = publica

        try:
            db.session.commit()

            flash(
                "Playlist actualizada correctamente.",
                "success",
            )

            return redirect(
                url_for("playlists.index")
            )

        except Exception:
            db.session.rollback()

            flash(
                "No fue posible actualizar la playlist.",
                "danger",
            )

    return render_template(
        "playlists/editar.html",
        playlist=playlist,
    )


@playlists_bp.route(
    "/<int:playlist_id>/agregar-cancion",
    methods=["POST"],
)
@login_required
@role_required("admin")
def agregar_cancion(playlist_id):
    playlist = Playlist.query.get_or_404(
        playlist_id
    )

    cancion_id = request.form.get(
        "cancion_id",
        "",
    ).strip()

    try:
        cancion_id = int(cancion_id)

    except ValueError:
        flash(
            "Selecciona una canción válida.",
            "warning",
        )

        return redirect(
            url_for(
                "playlists.detalle",
                playlist_id=playlist.id,
            )
        )

    cancion = db.session.get(
        Cancion,
        cancion_id,
    )

    if cancion is None:
        flash(
            "La canción seleccionada no existe.",
            "warning",
        )

        return redirect(
            url_for(
                "playlists.detalle",
                playlist_id=playlist.id,
            )
        )

    if cancion in playlist.canciones:
        flash(
            "La canción ya está en esta playlist.",
            "warning",
        )

        return redirect(
            url_for(
                "playlists.detalle",
                playlist_id=playlist.id,
            )
        )

    try:
        playlist.canciones.append(
            cancion
        )

        db.session.commit()

        flash(
            "Canción agregada a la playlist.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible agregar la canción.",
            "danger",
        )

    return redirect(
        url_for(
            "playlists.detalle",
            playlist_id=playlist.id,
        )
    )


@playlists_bp.route(
    "/<int:playlist_id>/quitar-cancion/"
    "<int:cancion_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def quitar_cancion(
    playlist_id,
    cancion_id,
):
    playlist = Playlist.query.get_or_404(
        playlist_id
    )

    cancion = Cancion.query.get_or_404(
        cancion_id
    )

    if cancion not in playlist.canciones:
        flash(
            "La canción no pertenece a esta playlist.",
            "warning",
        )

        return redirect(
            url_for(
                "playlists.detalle",
                playlist_id=playlist.id,
            )
        )

    try:
        playlist.canciones.remove(
            cancion
        )

        db.session.commit()

        flash(
            "Canción eliminada de la playlist.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible quitar la canción.",
            "danger",
        )

    return redirect(
        url_for(
            "playlists.detalle",
            playlist_id=playlist.id,
        )
    )


@playlists_bp.route(
    "/eliminar/<int:playlist_id>",
    methods=["POST"],
)
@login_required
@role_required("admin")
def eliminar(playlist_id):
    playlist = Playlist.query.get_or_404(
        playlist_id
    )

    try:
        playlist.canciones.clear()

        db.session.delete(
            playlist
        )

        db.session.commit()

        flash(
            "Playlist eliminada correctamente.",
            "success",
        )

    except Exception:
        db.session.rollback()

        flash(
            "No fue posible eliminar la playlist.",
            "danger",
        )

    return redirect(
        url_for("playlists.index")
    )