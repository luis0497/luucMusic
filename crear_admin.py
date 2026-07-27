import os
from getpass import getpass

from app import app
from extensions import db
from models.usuario import Usuario
from utils.security import hash_password


def main():
    nombre = os.getenv("ADMIN_NAME", "Administrador").strip()
    username = os.getenv("ADMIN_USER", "admin").strip()
    correo = os.getenv("ADMIN_EMAIL", "admin@luucmusic.com").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "") or getpass("Contraseña del administrador: ")

    if len(password) < 8:
        raise ValueError("La contraseña debe contener al menos 8 caracteres.")

    with app.app_context():
        usuario = Usuario.query.filter_by(usuario=username).first()

        if usuario:
            usuario.nombre = nombre
            usuario.correo = correo
            usuario.password = hash_password(password)
            usuario.activo = True
            usuario.token = None
            usuario.token_expira = None
            mensaje = "El usuario administrador fue actualizado."
        else:
            usuario = Usuario(
                nombre=nombre,
                usuario=username,
                correo=correo,
                password=hash_password(password),
                activo=True,
            )
            db.session.add(usuario)
            mensaje = "El usuario administrador fue creado."

        db.session.commit()
        print(mensaje)
        print(f"Usuario: {username}")


if __name__ == "__main__":
    main()
