import logging

from flask import Flask, render_template

from config import Config
from extensions import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    with app.app_context():
        import models  # noqa: F401

    from routes.auth import auth_bp
    from routes.dashboard import dashboard_bp
    from routes.generos import generos_bp
    from routes.artistas import artistas_bp
    from routes.albumes import albumes_bp
    from routes.canciones import canciones_bp
    from routes.playlists import playlists_bp
    from routes.usuarios import usuarios_bp
    from routes.configuracion import configuracion_bp
    from routes.catalogo import catalogo_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(generos_bp)
    app.register_blueprint(artistas_bp)
    app.register_blueprint(albumes_bp)
    app.register_blueprint(canciones_bp)
    app.register_blueprint(playlists_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(configuracion_bp)
    app.register_blueprint(catalogo_bp)

    @app.errorhandler(404)
    def pagina_no_encontrada(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def error_servidor(error):
        db.session.rollback()
        app.logger.exception("Error interno no controlado: %s", error)
        return render_template("errors/500.html"), 500

    if not app.debug:
        logging.basicConfig(level=logging.INFO)

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
