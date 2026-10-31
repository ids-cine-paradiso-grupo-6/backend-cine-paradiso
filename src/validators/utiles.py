from datetime import datetime
from flask import jsonify

def responder_json(datos=None, mensaje="", estado=200, exito=True):
    
    cuerpo = {
        "exito": exito,
        "mensaje": mensaje,
        "datos": datos if datos is not None else []
    }
    return jsonify(cuerpo), estado

def responder_error(mensaje="Ocurrió un error en la solicitud", estado=400, detalles=None):
    
    cuerpo = {
        "exito": False,
        "mensaje": mensaje
    }
    if detalles is not None:
        cuerpo["detalles"] = detalles
        
    return jsonify(cuerpo), estado

def convertir_a_datetime(str_fecha, formato="%Y-%m-%d %H:%M:%S"):

    if not str_fecha:
        return None
    try:
        return datetime.strptime(str(str_fecha).strip(), formato)
    except ValueError:
        return None


def convertir_a_str(obj_datetime, formato="%Y-%m-%d %H:%M:%S"):

    if not obj_datetime:
        return None
    if isinstance(obj_datetime, datetime):
        return obj_datetime.strftime(formato)
    return str(obj_datetime)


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