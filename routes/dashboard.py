from flask import Blueprint, render_template

from middleware.auth import login_required
from models.usuario import Usuario
from models.artista import Artista
from models.album import Album
from models.cancion import Cancion
from models.genero import Genero
from models.playlist import Playlist
from middleware.roles import role_required

dashboard_bp = Blueprint(
    "dashboard",
    __name__,
)


@dashboard_bp.route("/dashboard")
@login_required
@role_required("admin")
def home():
    estadisticas = {
        "usuarios": Usuario.query.count(),
        "artistas": Artista.query.count(),
        "albumes": Album.query.count(),
        "canciones": Cancion.query.count(),
        "generos": Genero.query.count(),
        "playlists": Playlist.query.count(),
    }

    canciones_recientes = (
        Cancion.query
        .order_by(Cancion.id.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "dashboard.html",
        estadisticas=estadisticas,
        canciones_recientes=canciones_recientes,
    )