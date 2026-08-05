from flask import (
    Blueprint,
    render_template,
    request,
)

from extensions import db
from middleware.auth import login_required
from middleware.roles import role_required
from models.album import Album
from models.artista import Artista
from models.cancion import Cancion
from models.genero import Genero


catalogo_bp = Blueprint(
    "catalogo",
    __name__,
    url_prefix="/catalogo",
)


@catalogo_bp.route("/")
@login_required
@role_required("usuario")
def index():
    busqueda = request.args.get(
        "buscar",
        "",
    ).strip()

    genero_id = request.args.get(
        "genero_id",
        "",
    ).strip()

    consulta = (
        Cancion.query
        .join(Album)
        .join(Artista)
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
                Artista.nombre.ilike(
                    f"%{busqueda}%"
                ),
                Genero.nombre.ilike(
                    f"%{busqueda}%"
                ),
            )
        )

    if genero_id:
        try:
            genero_id_int = int(
                genero_id
            )

            consulta = consulta.filter(
                Cancion.genero_id
                == genero_id_int
            )

        except ValueError:
            genero_id = ""

    canciones = consulta.order_by(
        Cancion.titulo.asc()
    ).all()

    generos = Genero.query.order_by(
        Genero.nombre.asc()
    ).all()

    return render_template(
        "catalogo/index.html",
        canciones=canciones,
        generos=generos,
        busqueda=busqueda,
        genero_id=genero_id,
    )