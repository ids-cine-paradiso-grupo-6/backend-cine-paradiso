from datetime import datetime
from flask import jsonify, request
from src.constants import MSG_EXITO, MSG_ERROR, ROL_ADMIN, MSG_ACCESO_DENEGADO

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

def validar_admin_token():
    # igual que validar_admin pero con el Bearer token que manda el front
    from db.db import ejecutar_consulta

    auth = request.headers.get("Authorization", "")
    partes = auth.split(" ")
    if len(partes) != 2 or partes[0] != "Bearer" or not partes[1]:
        return responder_error(mensaje=MSG_ACCESO_DENEGADO, estado=401)

    resultado = ejecutar_consulta("SELECT rol FROM usuarios WHERE token_sesion = %s", (partes[1],))
    if not resultado or resultado[0]["rol"] != ROL_ADMIN:
        return responder_error(mensaje=MSG_ACCESO_DENEGADO, estado=403)

    return None

def error(code, message, description, status):
    return {
        "errors": [{
            "code": code,
            "message": message,
            "level": "error",
            "description": description,
        }]
    }, status


def limpiar_fecha(valor):
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")
    return valor


def limpiar_registro(registro):
    if not registro:
        return registro
    resultado = {}
    for clave, valor in registro.items():
        resultado[clave] = limpiar_fecha(valor)
    return resultado


def limpiar_registros(registros):
    if not registros:
        return []
    return [limpiar_registro(r) for r in registros]


def parsear_id(valor):
    try:
        numero = int(valor)
    except (ValueError, TypeError):
        raise ValueError("El id debe ser un entero")
    if numero <= 0:
        raise ValueError("El id debe ser un entero positivo")
    return numero


def parsear_paginacion(args):
    try:
        limit = int(args.get("_limit", 10))
        offset = int(args.get("_offset", 0))
    except (ValueError, TypeError):
        raise ValueError("_limit y _offset deben ser enteros")
    if limit < 1 or limit > 100:
        raise ValueError("_limit debe estar entre 1 y 100")
    if offset < 0:
        raise ValueError("_offset debe ser mayor o igual a cero")
    return limit, offset


def generar_qr(id_compra, id_entrada):
    return f"CP-{id_compra}-{id_entrada}"