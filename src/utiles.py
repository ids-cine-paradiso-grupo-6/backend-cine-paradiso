from datetime import datetime
from flask import jsonify, request
from src.constantes import MSG_EXITO, MSG_ERROR, ROL_ADMIN, MSG_ACCESO_DENEGADO

def responder_json(datos=None, mensaje=MSG_EXITO, estado=200, exito=True):

    cuerpo = {
        "exito": exito,
        "mensaje": mensaje,
        "datos": datos if datos is not None else []
    }
    return jsonify(cuerpo), estado


def responder_error(mensaje=MSG_ERROR, estado=400, detalles=None):

    cuerpo = {
        "exito": False,
        "mensaje": mensaje
    }
    if detalles is not None:
        cuerpo["detalles"] = detalles
        
    return jsonify(cuerpo), estado


def convertir_cadena_a_datetime(cadena_fecha, formato="%Y-%m-%d %H:%M:%S"):

    if not cadena_fecha:
        return None
    try:
        return datetime.strptime(str(cadena_fecha).strip(), formato)
    except ValueError:
        return None


def convertir_datetime_a_cadena(objeto_datetime, formato="%Y-%m-%d %H:%M:%S"):

    if not objeto_datetime:
        return None
    if isinstance(objeto_datetime, datetime):
        return objeto_datetime.strftime(formato)
    return str(objeto_datetime)


def formatear_pelicula_dict(registro_pelicula):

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

def validar_admin():
    rol_usuario = request.headers.get("X-Usuario-Rol")
    if not rol_usuario or rol_usuario != ROL_ADMIN:
        return responder_error(mensaje=MSG_ACCESO_DENEGADO, estado=403)
        
    return None