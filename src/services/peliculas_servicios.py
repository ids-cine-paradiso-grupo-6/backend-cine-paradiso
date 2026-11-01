from db.db import ejecutar_consulta
from src.constantes import (
    MSG_PELICULA_CREADA,
    MSG_PELICULA_MODIFICADA,
    MSG_PELICULA_ELIMINADA,
    MSG_PELICULA_NO_ENCONTRADA
)

def obtener_peliculas():

    consulta = """
        SELECT id, imdb_id, titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa
        FROM peliculas
        WHERE activa = TRUE
    """
    peliculas = ejecutar_consulta(consulta)
    
    for pelicula in peliculas:
        pelicula["generos"] = obtener_generos(pelicula["id"])
        
    return peliculas


def obtener_pelicula_id(id_pelicula):
    consulta = """
        SELECT id, imdb_id, titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa
        FROM peliculas
        WHERE id = %s
    """
    resultados = ejecutar_consulta(consulta, (id_pelicula,))
    if not resultados:
        return None
        
    pelicula = resultados[0]
    pelicula["generos"] = obtener_generos(id_pelicula)
    return pelicula


def crear_pelicula(datos):

    consulta = """
        INSERT INTO peliculas (imdb_id, titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa)
        VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)
    """
    parametros = (
        datos.get("imdb_id"),
        datos.get("titulo"),
        datos.get("sinopsis"),
        datos.get("duracion_min"),
        datos.get("clasificacion"),
        datos.get("poster_url"),
        datos.get("fecha_estreno")
    )
    
    pelicula_id = ejecutar_consulta(consulta, parametros, return_id=True)
    if not pelicula_id:
        return None, "Error al registrar la película en la base de datos."


    generos_ids = datos.get("generos_ids", [])
    if generos_ids:
        asociar_genero(pelicula_id, generos_ids)

    return obtener_pelicula_id(pelicula_id), MSG_PELICULA_CREADA


def modificar_pelicula(id_pelicula, datos):
    """
    Actualiza los datos de una película existente mediante una sentencia SQL UPDATE explícita.
    Permite actualizaciones parciales (PATCH).
    """
    pelicula_actual = obtener_pelicula_id(id_pelicula)
    if not pelicula_actual:
        return None, MSG_PELICULA_NO_ENCONTRADA

    campos = []
    parametros = []

    # Construcción dinámica de los campos a modificar
    for campo in ["imdb_id", "titulo", "sinopsis", "duracion_min", "clasificacion", "poster_url", "fecha_estreno", "activa"]:
        if campo in datos:
            campos.append(f"{campo} = %s")
            parametros.append(datos[campo])

    if campos:
        parametros.append(id_pelicula)
        consulta = f"UPDATE peliculas SET {', '.join(campos)} WHERE id = %s"
        filas_afectadas = ejecutar_consulta(consulta, tuple(parametros))
        if filas_afectadas is None:
            return None, "Error al actualizar la película en la base de datos."

    # Actualizar géneros si se incluyeron en la petición
    if "generos_ids" in datos:
        # Se eliminan las relaciones anteriores y se insertan las nuevas
        ejecutar_consulta("DELETE FROM pelicula_genero WHERE pelicula_id = %s", (id_pelicula,))
        if datos["generos_ids"]:
            asociar_genero(id_pelicula, datos["generos_ids"])

    return obtener_pelicula_id(id_pelicula), MSG_PELICULA_MODIFICADA


def bajar_pelicula(id_pelicula):
    """
    Realiza una baja lógica de la película actualizando su estado 'activa' a FALSE.
    """
    pelicula_actual = obtener_pelicula_id(id_pelicula)
    if not pelicula_actual:
        return False, MSG_PELICULA_NO_ENCONTRADA

    consulta = "UPDATE peliculas SET activa = FALSE WHERE id = %s"
    filas_afectadas = ejecutar_consulta(consulta, (id_pelicula,))
    
    if filas_afectadas is None or filas_afectadas == 0:
        return False, "No se pudo dar de baja la película."

    return True, MSG_PELICULA_ELIMINADA


def obtener_generos():
    """
    Obtiene la lista completa de géneros cinematográficos ordenados alfabéticamente.
    """
    consulta = "SELECT id, nombre FROM generos ORDER BY nombre ASC"
    return ejecutar_consulta(consulta)


def crear_genero(datos):
    """
    Registra un nuevo género en la tabla 'generos' utilizando SQL explícito.
    """
    consulta = "INSERT INTO generos (nombre) VALUES (%s)"
    genero_id = ejecutar_consulta(consulta, (datos.get("nombre"),), return_id=True)
    
    if not genero_id:
        return None, "Error al registrar el género (es posible que ya exista)."
        
    return {"id": genero_id, "nombre": datos.get("nombre")}, "Género creado con éxito"


def obtener_genero_pelicula(pelicula_id):
    """
    Consulta los géneros asociados a una película mediante un JOIN explícito entre 
    'generos' y 'pelicula_genero'.
    """
    consulta = """
        SELECT g.id, g.nombre
        FROM generos g
        JOIN pelicula_genero pg ON g.id = pg.genero_id
        WHERE pg.pelicula_id = %s
    """
    return ejecutar_consulta(consulta, (pelicula_id,))


def asociar_genero(pelicula_id, generos_ids):
    """
    Inserta las asociaciones de géneros en la tabla intermedia 'pelicula_genero'.
    """
    for genero_id in generos_ids:
        consulta = "INSERT INTO pelicula_genero (pelicula_id, genero_id) VALUES (%s, %s)"
        ejecutar_consulta(consulta, (pelicula_id, genero_id))