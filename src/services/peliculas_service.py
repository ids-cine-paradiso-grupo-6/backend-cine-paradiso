from db.db import ejecutar_consulta
from src.constants import (
    CAMPOS_PELICULA_ACTUALIZABLES,
    MSG_PELICULA_CREADA,
    MSG_PELICULA_MODIFICADA,
    MSG_PELICULA_ELIMINADA,
    MSG_PELICULA_NO_ENCONTRADA
)


def _verificar_generos(generos_ids):
    if not generos_ids:
        return

    placeholders = ", ".join(["%s"] * len(generos_ids))
    encontrados = ejecutar_consulta(
        f"SELECT id FROM generos WHERE id IN ({placeholders})",
        tuple(generos_ids),
    )
    if encontrados is None:
        raise RuntimeError("No se pudieron verificar los géneros.")
    encontrados = {genero["id"] for genero in encontrados}
    faltantes = set(generos_ids) - encontrados
    if faltantes:
        ids = ", ".join(str(genero_id) for genero_id in sorted(faltantes))
        raise ValueError(f"No existen los siguientes géneros: {ids}.")


def _asociar_generos(pelicula_id, generos_ids):
    for genero_id in generos_ids:
        filas_afectadas = ejecutar_consulta(
            "INSERT INTO pelicula_genero (pelicula_id, genero_id) VALUES (%s, %s)",
            (pelicula_id, genero_id),
        )
        if filas_afectadas is None:
            raise RuntimeError("No se pudo asociar el género a la película.")


def obtener_peliculas():
    peliculas = ejecutar_consulta(
        """
        SELECT id, imdb_id, titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa
        FROM peliculas
        WHERE activa = TRUE
        """
    )
    if peliculas is None:
        raise RuntimeError("No se pudieron consultar las películas.")

    for pelicula in peliculas:
        pelicula["generos"] = obtener_generos(pelicula["id"])
    return peliculas


def obtener_pelicula_id(id_pelicula, incluir_inactivas=False):
    condicion_activa = "" if incluir_inactivas else " AND activa = TRUE"
    resultados = ejecutar_consulta(
        f"""
        SELECT id, imdb_id, titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa
        FROM peliculas
        WHERE id = %s{condicion_activa}
        """,
        (id_pelicula,),
    )
    if resultados is None:
        raise RuntimeError("No se pudo consultar la película.")
    if not resultados:
        return None

    pelicula = resultados[0]
    pelicula["generos"] = obtener_generos(id_pelicula)
    return pelicula


def crear_pelicula(datos):
    generos_ids = [int(genero_id) for genero_id in datos.get("generos_ids", [])]

    _verificar_generos(generos_ids)
        
    pelicula_id = ejecutar_consulta(
        """
        INSERT INTO peliculas (titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa)
        VALUES (%s, %s, %s, %s, %s, %s, TRUE)
        """,
        (
            datos.get("titulo").strip(),
            datos.get("sinopsis"),
            int(datos.get("duracion_min")),
            datos.get("clasificacion"),
            datos.get("poster_url"),
            datos.get("fecha_estreno"),
        ),
        return_id=True,
    )
    if pelicula_id is None:
        raise RuntimeError("No se pudo registrar la película.")
    _asociar_generos(pelicula_id, generos_ids)
    return obtener_pelicula_id(pelicula_id), MSG_PELICULA_CREADA

def crear_pelicula_por_imdb(datos):
    generos_ids = [int(genero_id) for genero_id in datos.get("generos_ids", [])]

    _verificar_generos(generos_ids)
    pelicula_id = ejecutar_consulta(
        """
        INSERT INTO peliculas (imdb_id, titulo, sinopsis, duracion_min, clasificacion, poster_url, fecha_estreno, activa)
        VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE)
        """,
        (
            datos.get("imdb_id").strip(),
            datos.get("titulo").strip(),
            datos.get("sinopsis"),
            int(datos.get("duracion_min")),
            datos.get("clasificacion"),
            datos.get("poster_url"),
            datos.get("fecha_estreno"),
        ),
        return_id=True,
    )
    if pelicula_id is None:
        raise RuntimeError("No se pudo registrar la película.")
    _asociar_generos(pelicula_id, generos_ids)
    return obtener_pelicula_id(pelicula_id), MSG_PELICULA_CREADA


def modificar_pelicula(id_pelicula, datos):
    generos_ids = [int(genero_id) for genero_id in datos.get("generos_ids", [])]
    campos = [campo for campo in CAMPOS_PELICULA_ACTUALIZABLES if campo in datos]
    valores = [datos[campo] for campo in campos]
    if "imdb_id" in datos:
        valores[campos.index("imdb_id")] = datos["imdb_id"].strip()
    if "titulo" in datos:
        valores[campos.index("titulo")] = datos["titulo"].strip()
    if "duracion_min" in datos:
        valores[campos.index("duracion_min")] = int(datos["duracion_min"])

    pelicula_actual = ejecutar_consulta(
        "SELECT id FROM peliculas WHERE id = %s",
        (id_pelicula,),
    )
    if pelicula_actual is None:
        raise RuntimeError("No se pudo consultar la película.")
    if not pelicula_actual:
        return None, MSG_PELICULA_NO_ENCONTRADA

    _verificar_generos(generos_ids)

    if campos:
        asignaciones = ", ".join(f"{campo} = %s" for campo in campos)
        filas_afectadas = ejecutar_consulta(
            f"UPDATE peliculas SET {asignaciones} WHERE id = %s",
            tuple(valores + [id_pelicula]),
        )
        if filas_afectadas is None:
            raise RuntimeError("No se pudo actualizar la película.")

    if "generos_ids" in datos:
        filas_eliminadas = ejecutar_consulta(
            "DELETE FROM pelicula_genero WHERE pelicula_id = %s",
            (id_pelicula,),
        )
        if filas_eliminadas is None:
            raise RuntimeError("No se pudieron actualizar los géneros de la película.")
        _asociar_generos(id_pelicula, generos_ids)

    return obtener_pelicula_id(id_pelicula, incluir_inactivas=True), MSG_PELICULA_MODIFICADA


def bajar_pelicula(id_pelicula):
    pelicula = ejecutar_consulta(
        "SELECT id FROM peliculas WHERE id = %s AND activa = TRUE",
        (id_pelicula,),
    )
    if pelicula is None:
        raise RuntimeError("No se pudo dar de baja la película.")
    if not pelicula:
        return False, MSG_PELICULA_NO_ENCONTRADA

    funciones_eliminadas = ejecutar_consulta(
        "DELETE FROM funciones WHERE pelicula_id = %s",
        (id_pelicula,),
    )
    if funciones_eliminadas is None:
        raise RuntimeError("No se pudo dar de baja la película.")

    filas_afectadas = ejecutar_consulta(
        "DELETE FROM peliculas WHERE id = %s",
        (id_pelicula,),
    )
    if filas_afectadas is None:
        raise RuntimeError("No se pudo dar de baja la película.")
    if filas_afectadas == 0:
        return False, MSG_PELICULA_NO_ENCONTRADA

    return True, MSG_PELICULA_ELIMINADA


def obtener_generos(pelicula_id=None):
    if pelicula_id is not None:
        generos = ejecutar_consulta(
            """
            SELECT g.id, g.nombre
            FROM generos g
            JOIN pelicula_genero pg ON g.id = pg.genero_id
            WHERE pg.pelicula_id = %s
            """,
            (pelicula_id,),
        )
    else:
        generos = ejecutar_consulta(
            "SELECT id, nombre FROM generos ORDER BY nombre ASC"
        )
    if generos is None:
        raise RuntimeError("No se pudieron consultar los géneros.")
    return generos


def crear_genero(datos):
    nombre = datos["nombre"].strip()

    genero_id = ejecutar_consulta(
        "INSERT INTO generos (nombre) VALUES (%s)",
        (nombre,),
        return_id=True,
    )
    if genero_id is None:
        raise RuntimeError("No se pudo registrar el género.")
    return {"id": genero_id, "nombre": nombre}, "Género creado con éxito"


def obtener_genero_pelicula(pelicula_id):
    return obtener_generos(pelicula_id)
