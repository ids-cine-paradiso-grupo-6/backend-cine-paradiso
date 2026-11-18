import os
from datetime import datetime
import requests

from db.db import ejecutar_consulta
from src.services.peliculas_service import crear_pelicula_por_imdb

OMDB_URL = "https://www.omdbapi.com/"


def pedir_a_omdb(parametros):
    api_key = os.getenv("OMDB_API_KEY")
    if not api_key:
        raise RuntimeError("Falta OMDB_API_KEY en el .env")

    parametros = dict(parametros, apikey=api_key, plot="full")
    respuesta = requests.get(OMDB_URL, params=parametros, timeout=10)
    respuesta.raise_for_status()
    datos = respuesta.json()

    if datos.get("Response") != "True":
        raise ValueError(datos.get("Error", "OMDb no devolvió nada"))
    return datos


def buscar_en_omdb(id_o_titulo):
    # si arranca con tt es un id de imdb, sino lo busco por titulo
    if id_o_titulo.startswith("tt"):
        return pedir_a_omdb({"i": id_o_titulo})
    return pedir_a_omdb({"t": id_o_titulo})


def limpiar(valor):
    # omdb pone "N/A" cuando no tiene el dato
    if not valor or valor == "N/A":
        return None
    return valor


def pasar_duracion(runtime):
    # viene como "148 min"
    try:
        return int(runtime.split()[0])
    except (AttributeError, ValueError, IndexError):
        return None


def pasar_fecha(released):
    # viene como "16 Jul 2010"
    try:
        return datetime.strptime(released, "%d %b %Y").date()
    except (TypeError, ValueError):
        return None


def obtener_o_crear_genero(nombre):
    resultado = ejecutar_consulta("SELECT id FROM generos WHERE nombre = %s", (nombre,))
    if resultado:
        return resultado[0]["id"]
    return ejecutar_consulta("INSERT INTO generos (nombre) VALUES (%s)", (nombre,), return_id=True)


def pelicula_existe(imdb_id):
    return bool(ejecutar_consulta("SELECT id FROM peliculas WHERE imdb_id = %s", (imdb_id,)))


def importar_pelicula(id_o_titulo):
    # devuelvo (pelicula, mensaje, estado http) asi lo usa tanto el script como el endpoint
    try:
        datos_omdb = buscar_en_omdb(id_o_titulo)
    except ValueError as e:
        if "not found" in str(e).lower():
            return None, f"OMDb no encontró '{id_o_titulo}'", 404
        return None, f"OMDb respondió con error: {e}", 502
    except requests.RequestException as e:
        return None, f"No se pudo conectar con OMDb: {e}", 502

    imdb_id = datos_omdb["imdbID"]

    if pelicula_existe(imdb_id):
        return None, f"{datos_omdb['Title']} ({imdb_id}) ya estaba cargada", 409

    duracion = pasar_duracion(datos_omdb.get("Runtime"))
    if not duracion:
        # duracion_min es NOT NULL en la tabla, asi que sin esto no la puedo meter
        return None, f"{datos_omdb['Title']} no tiene duración en OMDb, no se puede cargar", 400

    generos = limpiar(datos_omdb.get("Genre")) or ""
    generos_ids = [obtener_o_crear_genero(g.strip()) for g in generos.split(",") if g.strip()]

    datos = {
        "imdb_id": imdb_id,
        "titulo": datos_omdb["Title"],
        "sinopsis": limpiar(datos_omdb.get("Plot")),
        "duracion_min": duracion,
        "clasificacion": limpiar(datos_omdb.get("Rated")),
        "poster_url": limpiar(datos_omdb.get("Poster")),
        "fecha_estreno": pasar_fecha(datos_omdb.get("Released")),
        "generos_ids": generos_ids,
    }
    pelicula, mensaje = crear_pelicula_por_imdb(datos)
    return pelicula, mensaje, 201 if pelicula else 500
