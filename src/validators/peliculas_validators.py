from src.constants import MSG_DATOS_INVALIDOS

def validar_creacion_pelicula(datos):

    if not datos or not isinstance(datos, dict):
        return False, MSG_DATOS_INVALIDOS

    imdb_id = datos.get("imdb_id")
    titulo = datos.get("titulo")
    duracion_min = datos.get("duracion_min")

    if not imdb_id or not str(imdb_id).strip():
        return False, "El campo 'imdb_id' es obligatorio y no puede estar vacío."

    if not titulo or not str(titulo).strip():
        return False, "El campo 'titulo' es obligatorio y no puede estar vacío."

    if duracion_min is None:
        return False, "El campo 'duracion_min' es obligatorio."
    
    try:
        duracion = int(duracion_min)
        if duracion <= 0:
            return False, "La duración de la película debe ser mayor a cero minutos."
    except (ValueError, TypeError):
        return False, "El campo 'duracion_min' debe ser un número entero válido."

    return True, None

def validar_actualizacion_pelicula(datos):

    if not datos or not isinstance(datos, dict):
        return False, MSG_DATOS_INVALIDOS

    if "duracion_min" in datos and datos["duracion_min"] is not None:
        try:
            duracion = int(datos["duracion_min"])
            if duracion <= 0:
                return False, "La duración de la película debe ser mayor a cero minutos."
        except (ValueError, TypeError):
            return False, "El campo 'duracion_min' debe ser un número entero válido."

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
    if not datos or not isinstance(datos, dict):
        return False, MSG_DATOS_INVALIDOS

    nombre = datos.get("nombre")
    if not nombre or not str(nombre).strip():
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