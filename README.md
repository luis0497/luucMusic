# luucMusic

Sistema web administrativo de streaming musical desarrollado con Flask, SQLAlchemy y MySQL.

## Funciones

- Inicio y cierre de sesión mediante token con expiración configurable.
- Dashboard con estadísticas.
- CRUD de artistas, álbumes, canciones, géneros y usuarios.
- Creación de playlists y asociación de canciones.
- Configuración del tiempo de vigencia del token.

## Instalación local

1. Crea y activa un entorno virtual.
2. Instala las dependencias:

```bash
pip install -r requirements.txt
```

3. Copia `.env.example` como `.env` y completa las credenciales.
4. Importa `database/musicclub.sql` en MySQL.
5. Crea el administrador:

```bash
python crear_admin.py
```

6. Ejecuta la aplicación:

```bash
python app.py
```

## Producción

El punto de entrada WSGI es:

```text
wsgi:application
```

Para un servidor compatible con Gunicorn:

```bash
gunicorn wsgi:application
```

En producción configura `SESSION_COOKIE_SECURE=true` cuando el sitio use HTTPS. Nunca publiques el archivo `.env` ni credenciales reales.
