from pathlib import Path
from uuid import uuid4

from werkzeug.utils import secure_filename


IMAGENES_PERMITIDAS = {
    "png",
    "jpg",
    "jpeg",
    "webp",
}

AUDIOS_PERMITIDOS = {
    "mp3",
    "wav",
    "ogg",
    "m4a",
}


def obtener_extension(nombre_archivo):
    if "." not in nombre_archivo:
        return ""

    return nombre_archivo.rsplit(
        ".",
        1,
    )[1].lower()


def guardar_archivo(
    archivo,
    carpeta,
    extensiones_permitidas,
):
    if archivo is None or not archivo.filename:
        return None

    extension = obtener_extension(
        archivo.filename
    )

    if extension not in extensiones_permitidas:
        raise ValueError(
            "El tipo de archivo no está permitido."
        )

    nombre_original = secure_filename(
        archivo.filename
    )

    nombre_seguro = (
        f"{uuid4().hex}_"
        f"{nombre_original}"
    )

    carpeta = Path(carpeta)
    carpeta.mkdir(
        parents=True,
        exist_ok=True,
    )

    ruta_completa = carpeta / nombre_seguro

    archivo.save(
        str(ruta_completa)
    )

    return nombre_seguro