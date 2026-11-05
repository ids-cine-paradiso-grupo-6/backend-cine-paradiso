from db.db import ejecutar_consulta, ejecutar_transaccion
from src.constants import (
    MSG_PELICULA_CREADA,
    MSG_PELICULA_MODIFICADA,
    MSG_PELICULA_ELIMINADA,
    MSG_PELICULA_NO_ENCONTRADA,
)


_CAMPOS_ACTUALIZABLES = (
    "imdb_id",
    "titulo",
    "sinopsis",
    "duracion_min",
    "clasificacion",
    "poster_url",
    "fecha_estreno",
    "activa",
)


def _verificar_generos(cursor, generos_ids):
    if not generos_ids:
        return

    placeholders = ", ".join(["%s"] * len(generos_ids))
    cursor.execute(
        f"SELECT id FROM generos WHERE id IN ({placeholders})",
        tuple(generos_ids),
    )
    encontrados = {genero["id"] for genero in cursor.fetchall()}
    faltantes = set(generos_ids) - encontrados
    if faltantes:
        ids = ", ".join(str(genero_id) for genero_id in sorted(faltantes))
        raise ValueError(f"No existen los siguientes géneros: {ids}.")


def _asociar_generos(cursor, pelicula_id, generos_ids):
    if generos_ids:
        cursor.executemany(
            "INSERT INTO pelicula_genero (pelicula_id, genero_id) VALUES (%s, %s)",
            [(pelicula_id, genero_id) for genero_id in generos_ids],
        )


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

    def insertar(cursor):
        cursor.execute(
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
        )
        pelicula_id = cursor.lastrowid
        _verificar_generos(cursor, generos_ids)
        _asociar_generos(cursor, pelicula_id, generos_ids)
        return pelicula_id

    pelicula_id = ejecutar_transaccion(insertar)
    return obtener_pelicula_id(pelicula_id), MSG_PELICULA_CREADA


def modificar_pelicula(id_pelicula, datos):
    generos_ids = [int(genero_id) for genero_id in datos.get("generos_ids", [])]
    campos = [campo for campo in _CAMPOS_ACTUALIZABLES if campo in datos]
    valores = [datos[campo] for campo in campos]
    if "imdb_id" in datos:
        valores[campos.index("imdb_id")] = datos["imdb_id"].strip()
    if "titulo" in datos:
        valores[campos.index("titulo")] = datos["titulo"].strip()
    if "duracion_min" in datos:
        valores[campos.index("duracion_min")] = int(datos["duracion_min"])

    def actualizar(cursor):
        cursor.execute(
            "SELECT id FROM peliculas WHERE id = %s AND activa = TRUE",
            (id_pelicula,),
        )
        if not cursor.fetchone():
            return False

        if generos_ids:
            _verificar_generos(cursor, generos_ids)

        if campos:
            asignaciones = ", ".join(f"{campo} = %s" for campo in campos)
            cursor.execute(
                f"UPDATE peliculas SET {asignaciones} WHERE id = %s",
                tuple(valores + [id_pelicula]),
            )

        if "generos_ids" in datos:
            cursor.execute(
                "DELETE FROM pelicula_genero WHERE pelicula_id = %s",
                (id_pelicula,),
            )
            _asociar_generos(cursor, id_pelicula, generos_ids)
        return True

    if not ejecutar_transaccion(actualizar):
        return None, MSG_PELICULA_NO_ENCONTRADA
    return obtener_pelicula_id(id_pelicula, incluir_inactivas=True), MSG_PELICULA_MODIFICADA


def bajar_pelicula(id_pelicula):
    def dar_de_baja(cursor):
        cursor.execute(
            "UPDATE peliculas SET activa = FALSE WHERE id = %s AND activa = TRUE",
            (id_pelicula,),
        )
        return cursor.rowcount > 0

    if not ejecutar_transaccion(dar_de_baja):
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

    def insertar(cursor):
        cursor.execute("INSERT INTO generos (nombre) VALUES (%s)", (nombre,))
        return cursor.lastrowid

    genero_id = ejecutar_transaccion(insertar)
    return {"id": genero_id, "nombre": nombre}, "Género creado con éxito"


def obtener_genero_pelicula(pelicula_id):
    return obtener_generos(pelicula_id)
