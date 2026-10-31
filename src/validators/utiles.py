from datetime import datetime
from flask import jsonify
from src.utils.constantes import MSG_EXITO, MSG_ERROR

def responder_json(datos=None, mensaje=MSG_EXITO, estado=200, exito=True):
    """
    Genera una respuesta JSON con formato estandarizado para toda la API,
    utilizando las constantes globales.
    """
    cuerpo = {
        "exito": exito,
        "mensaje": mensaje,
        "datos": datos if datos is not None else []
    }
    return jsonify(cuerpo), estado


def responder_error(mensaje=MSG_ERROR, estado=400, detalles=None):
    """
    Genera una respuesta JSON estandarizada para errores utilizando constantes.
    """
    cuerpo = {
        "exito": False,
        "mensaje": mensaje
    }
    if detalles is not None:
        cuerpo["detalles"] = detalles
        
    return jsonify(cuerpo), estado


def convertir_cadena_a_datetime(cadena_fecha, formato="%Y-%m-%d %H:%M:%S"):
    """
    Convierte un texto con fecha/hora a un objeto datetime de Python.
    Garantiza el manejo de fecha y hora en un único tipo DATETIME (exigido por la cátedra).
    """
    if not cadena_fecha:
        return None
    try:
        return datetime.strptime(str(cadena_fecha).strip(), formato)
    except ValueError:
        return None


def convertir_datetime_a_cadena(objeto_datetime, formato="%Y-%m-%d %H:%M:%S"):
    """
    Convierte un objeto datetime de Python o MySQL a texto legible para el JSON.
    """
    if not objeto_datetime:
        return None
    if isinstance(objeto_datetime, datetime):
        return objeto_datetime.strftime(formato)
    return str(objeto_datetime)


def formatear_pelicula_dict(registro_pelicula):
    """
    Formatea y limpia el diccionario de un registro de la tabla 'peliculas'
    antes de enviarlo como respuesta JSON.
    """
    if not registro_pelicula:
        return None
        
    return {
        "id": registro_pelicula.get("id"),
        "imdb_id": registro_pelicula.get("imdb_id"),
        "titulo": registro_pelicula.get("titulo"),
        "sinopsis": registro_pelicula.get("sinopsis"),
        "duracion_min": registro_pelicula.get("duracion_min"),
        "clasificacion": registro_pelicula.get("clasificacion"),
        "poster_url": registro_pelicula.get("poster_url"),
        "fecha_estreno": str(registro_pelicula.get("fecha_estreno")) if registro_pelicula.get("fecha_estreno") else None,
        "activa": bool(registro_pelicula.get("activa", True))
    }