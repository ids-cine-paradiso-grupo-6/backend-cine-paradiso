from datetime import date
import mysql.connector
from db.db import obtener_conexion

from src.constants import (
    CAMPOS_CREACION,
    CAMPOS_PELICULA,
    CAMPOS_TEXTO_OPCIONALES,
    MSG_DATOS_INVALIDOS,
)


def _es_entero_positivo(valor):
    if isinstance(valor, bool) or not isinstance(valor, (int, str)):
        return False
    if isinstance(valor, str) and not valor.strip().isdigit():
        return False
    try:
        return int(valor) > 0
    except ValueError:
        return False


def _validar_generos_ids(generos_ids, permitir_lista_vacia):
    if not isinstance(generos_ids, list):
        return False, "El campo 'generos_ids' debe ser una lista."
    if not permitir_lista_vacia and not generos_ids:
        return False, "La lista 'generos_ids' no puede estar vacía."
    if any(not _es_entero_positivo(genero_id) for genero_id in generos_ids):
        return False, "Todos los IDs de géneros deben ser números enteros positivos."
    if len({int(genero_id) for genero_id in generos_ids}) != len(generos_ids):
        return False, "La lista 'generos_ids' no puede contener IDs duplicados."
    return True, None


def _validar_fecha_estreno(fecha):
    if fecha is None:
        return True, None
    try:
        date.fromisoformat(fecha)
    except (TypeError, ValueError):
        return False, "El campo 'fecha_estreno' debe tener formato YYYY-MM-DD."
    return True, None

def validar_creacion_pelicula(datos):

    if not isinstance(datos, dict) or not datos:
        return False, MSG_DATOS_INVALIDOS

    campos_desconocidos = set(datos) - CAMPOS_CREACION
    if campos_desconocidos:
        return False, f"Campos no permitidos: {', '.join(sorted(campos_desconocidos))}."

    titulo = datos.get("titulo")
    duracion_min = datos.get("duracion_min")

    if not isinstance(titulo, str) or not titulo.strip():
        return False, "El campo 'titulo' es obligatorio y no puede estar vacío."
    

    if duracion_min is None:
        return False, "El campo 'duracion_min' es obligatorio."

    if not _es_entero_positivo(duracion_min):
        return False, "El campo 'duracion_min' debe ser un número entero válido."

    for campo in CAMPOS_TEXTO_OPCIONALES:
        if campo in datos and datos[campo] is not None and not isinstance(datos[campo], str):
            return False, f"El campo '{campo}' debe ser texto o null."
    if "fecha_estreno" in datos:
        valido, error = _validar_fecha_estreno(datos["fecha_estreno"])
        if not valido:
            return False, error
    if "generos_ids" in datos:
        valido, error = _validar_generos_ids(datos["generos_ids"], permitir_lista_vacia=True)
        if not valido:
            return False, error

    return True, None


def validar_actualizacion_pelicula(datos):

    if not isinstance(datos, dict) or not datos:
        return False, MSG_DATOS_INVALIDOS

    campos_desconocidos = set(datos) - CAMPOS_PELICULA
    if campos_desconocidos:
        return False, f"Campos no permitidos: {', '.join(sorted(campos_desconocidos))}."
    if not set(datos) & CAMPOS_PELICULA:
        return False, "Debe proporcionar al menos un campo para actualizar."

    if "imdb_id" in datos and (not isinstance(datos["imdb_id"], str) or not datos["imdb_id"].strip()):
        return False, "El campo 'imdb_id' no puede estar vacío."
    if "titulo" in datos and (not isinstance(datos["titulo"], str) or not datos["titulo"].strip()):
        return False, "El campo 'titulo' no puede estar vacío."
    if "duracion_min" in datos and not _es_entero_positivo(datos["duracion_min"]):
        return False, "El campo 'duracion_min' debe ser un número entero positivo."
    if "activa" in datos and not isinstance(datos["activa"], bool):
        return False, "El campo 'activa' debe ser booleano."
    if "fecha_estreno" in datos and datos["fecha_estreno"] is not None:
        valido, error = _validar_fecha_estreno(datos["fecha_estreno"])
        if not valido:
            return False, error
    for campo in CAMPOS_TEXTO_OPCIONALES:
        if campo in datos and datos[campo] is not None and not isinstance(datos[campo], str):
            return False, f"El campo '{campo}' debe ser texto o null."
    if "generos_ids" in datos:
        valido, error = _validar_generos_ids(datos["generos_ids"], permitir_lista_vacia=True)
        if not valido:
            return False, error

    return True, None


def validar_id_pelicula(id_pelicula):

    try:
        id_num = int(id_pelicula)
        if id_num <= 0:
            return False, "El ID de la película debe ser un número entero mayor a cero."
        return True, None
    except (ValueError, TypeError):
        return False, "El formato del ID de la película es inválido."

def validar_genero(datos):
    if not isinstance(datos, dict) or not datos:
        return False, MSG_DATOS_INVALIDOS

    nombre = datos.get("nombre")
    if not isinstance(nombre, str) or not nombre.strip():
        return False, "El nombre del género es obligatorio y no puede estar vacío."

    return True, None

def validar_importacion_omdb(datos):

    if not datos or not isinstance(datos, dict):
        return False, MSG_DATOS_INVALIDOS

    busqueda = datos.get("busqueda")
    if not isinstance(busqueda, str) or not busqueda.strip():
        return False, "El campo 'busqueda' es obligatorio (id de IMDb tipo 'tt1375666' o título)."

    if len(busqueda.strip()) > 200:
        return False, "El campo 'busqueda' no puede superar los 200 caracteres."

    return True, None

def validar_asignacion_generos(datos):

    if not datos or not isinstance(datos, dict):
        return False, MSG_DATOS_INVALIDOS

    generos_ids = datos.get("generos_ids")
    if not isinstance(generos_ids, list) or len(generos_ids) == 0:
        return False, "Debe proporcionar una lista no vacía de identificadores de géneros ('generos_ids')."

    for genero_id in generos_ids:
        try:
            if int(genero_id) <= 0:
                return False, "Todos los IDs de géneros deben ser números enteros positivos."
        except (ValueError, TypeError):
            return False, "La lista 'generos_ids' contiene valores no numéricos."

    return True, None

def titulo_repetido(datos):
    titulo = datos.get("titulo").strip()
        
    conexion = None
    cursor = None
    try:
        conexion = obtener_conexion() 
        cursor = conexion.cursor(dictionary=True)
        
        cursor.execute("SELECT titulo FROM peliculas WHERE titulo = %s", (titulo,))
        titulo_existente = cursor.fetchone()
        
        if titulo_existente:
            return {"error": "El titulo ya está registrado."}, 409
        
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
        
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

def titulo_repetido_imdb(datos):
    titulo = datos.get("busqueda").strip()
        
    conexion = None
    cursor = None
    try:
        conexion = obtener_conexion() 
        cursor = conexion.cursor(dictionary=True)
        
        cursor.execute("SELECT titulo FROM peliculas WHERE titulo = %s", (titulo,))
        titulo_existente = cursor.fetchone()
        
        if titulo_existente:
            return {"error": "El titulo ya está registrado."}, 409
        
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
        
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()