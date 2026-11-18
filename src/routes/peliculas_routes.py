from flask import Blueprint, request
from src.utils import responder_json, responder_error, validar_admin_token
from src.services.omdb_service import importar_pelicula
from src.constants import (
    MSG_RECURSO_NO_ENCONTRADO,
    MSG_ERROR_SERVIDOR,
    MSG_PELICULA_NO_ENCONTRADA,
)
from src.validators.peliculas_validators import (
    validar_creacion_pelicula,
    validar_actualizacion_pelicula,
    validar_id_pelicula,
    validar_genero,
    validar_asignacion_generos,
    validar_importacion_omdb,
    titulo_repetido,
    titulo_repetido_imdb
)
from src.services.peliculas_service import (
    obtener_peliculas,
    obtener_pelicula_id,
    crear_pelicula,
    modificar_pelicula,
    bajar_pelicula,
    obtener_generos,
    crear_genero
)

peliculas_bp = Blueprint("peliculas_bp", __name__)

@peliculas_bp.route("/peliculas", methods=["GET"])
def listar_peliculas():

    try:
        peliculas = obtener_peliculas()
        return responder_json(datos=peliculas, estado=200)
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))


@peliculas_bp.route("/peliculas/<int:id_pelicula>", methods=["GET"])
def obtener_pelicula_por_id(id_pelicula):

    es_valido, mensaje_error = validar_id_pelicula(id_pelicula)
    if not es_valido:
        return responder_error(mensaje=mensaje_error, estado=400)

    try:
        pelicula = obtener_pelicula_id(id_pelicula)
        if not pelicula:
            return responder_error(mensaje=MSG_RECURSO_NO_ENCONTRADO, estado=404)
        return responder_json(datos=pelicula, estado=200)
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))


@peliculas_bp.route("/peliculas", methods=["POST"])
def registrar_pelicula():
    error_acceso = validar_admin_token()
    if error_acceso:
        return error_acceso
    
    datos = request.get_json(silent=True)
    es_valido, mensaje_error = validar_creacion_pelicula(datos)
    if not es_valido:
        return responder_error(mensaje=mensaje_error, estado=400)

    pelicula_repetida = titulo_repetido(datos)
    if pelicula_repetida:
        return pelicula_repetida

    try:
        resultado, mensaje = crear_pelicula(datos)
        if not resultado:
            return responder_error(mensaje=mensaje, estado=500)

        return responder_json(datos=resultado, mensaje=mensaje, estado=201)
    except ValueError as e:
        return responder_error(mensaje=str(e), estado=400)
    except IntegrityError as e:
        return responder_error(mensaje="La película o alguna asociación ya existe.", estado=409, detalles=str(e))
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))


# body: {"busqueda": "tt1375666"} o {"busqueda": "The Matrix"}
@peliculas_bp.route("/peliculas/importar", methods=["POST"])
def importar_pelicula_omdb():
    error_acceso = validar_admin_token()
    if error_acceso:
        return error_acceso

    datos = request.get_json(silent=True)
    es_valido, mensaje_error = validar_importacion_omdb(datos)
    if not es_valido:
        return responder_error(mensaje=mensaje_error, estado=400)

    pelicula_repetida = titulo_repetido_imdb(datos)
    if pelicula_repetida:
        return pelicula_repetida
    try:
        pelicula, mensaje, estado = importar_pelicula(datos["busqueda"].strip())
        if not pelicula:
            return responder_error(mensaje=mensaje, estado=estado)

        return responder_json(datos=pelicula, mensaje=mensaje, estado=estado)
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))


@peliculas_bp.route("/peliculas/<int:id_pelicula>", methods=["PATCH"])
def actualizar_pelicula(id_pelicula):    
    error_acceso = validar_admin_token()
    if error_acceso:
        return error_acceso
    
    es_valido, mensaje_error = validar_id_pelicula(id_pelicula)
    if not es_valido:
        return responder_error(mensaje=mensaje_error, estado=400)

    datos = request.get_json(silent=True)
    es_valido_act, error_act = validar_actualizacion_pelicula(datos)
    if not es_valido_act:
        return responder_error(mensaje=error_act, estado=400)

    try:
        resultado, mensaje = modificar_pelicula(id_pelicula, datos)
        if not resultado:
            return responder_error(
                mensaje=mensaje,
                estado=404 if mensaje == MSG_PELICULA_NO_ENCONTRADA else 500,
            )

        return responder_json(datos=resultado, mensaje=mensaje, estado=200)
    except ValueError as e:
        return responder_error(mensaje=str(e), estado=400)
    except IntegrityError as e:
        return responder_error(mensaje="La película o alguna asociación ya existe.", estado=409, detalles=str(e))
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))


@peliculas_bp.route("/peliculas/<int:id_pelicula>", methods=["DELETE"])
def eliminar_pelicula(id_pelicula):
    error_acceso = validar_admin_token()
    if error_acceso:
        return error_acceso
    
    es_valido, mensaje_error = validar_id_pelicula(id_pelicula)
    if not es_valido:
        return responder_error(mensaje=mensaje_error, estado=400)

    try:
        exito, mensaje = bajar_pelicula(id_pelicula)
        if not exito:
            return responder_error(
                mensaje=mensaje,
                estado=404 if mensaje == MSG_PELICULA_NO_ENCONTRADA else 500,
            )

        return responder_json(mensaje=mensaje, estado=200)
    except IntegrityError as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))



@peliculas_bp.route("/generos", methods=["GET"])
def listar_generos():

    try:
        generos = obtener_generos()
        return responder_json(datos=generos, estado=200)
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))


@peliculas_bp.route("/generos", methods=["POST"])
def registrar_genero():
    
    error_acceso = validar_admin_token()
    if error_acceso:
        return error_acceso
    
    datos = request.get_json(silent=True)
    es_valido, mensaje_error = validar_genero(datos)
    if not es_valido:
        return responder_error(mensaje=mensaje_error, estado=400)

    try:
        resultado, mensaje = crear_genero(datos)
        if not resultado:
            return responder_error(mensaje=mensaje, estado=500)

        return responder_json(datos=resultado, mensaje=mensaje, estado=201)
    except IntegrityError as e:
        return responder_error(
            mensaje="El género ya existe.",
            estado=409,
            detalles=str(e),
        )
    except Exception as e:
        return responder_error(mensaje=MSG_ERROR_SERVIDOR, estado=500, detalles=str(e))