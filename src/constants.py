# Roles de Usuario
ROL_CLIENTE = "cliente"
ROL_ADMIN = "admin"

# Estados de Reservas
ESTADO_RESERVA_PENDIENTE = "pendiente"
ESTADO_RESERVA_CONFIRMADA = "confirmada"
ESTADO_RESERVA_CANCELADA = "cancelada"

# Tipos de Servicios Adicionales
TIPO_SERVICIO_COMIDA = "comida"
TIPO_SERVICIO_BEBIDA = "bebida"
TIPO_SERVICIO_ESTACIONAMIENTO = "estacionamiento"
TIPO_SERVICIO_VIP = "vip"
TIPO_SERVICIO_OTRO = "otro"

# Mensajes Estándar
MSG_EXITO = "Operación realizada con éxito"
MSG_ERROR = "Ha ocurrido un error"
MSG_ERROR_SERVIDOR = "Error interno en el servidor"
MSG_RECURSO_NO_ENCONTRADO = "El recurso solicitado no existe"
MSG_DATOS_INVALIDOS = "Los datos proporcionados son inválidos o incompletos"
MSG_ACCESO_DENEGADO = "No cuenta con los permisos necesarios para realizar esta acción"
MSG_CREDENCIALES_INVALIDAS = "Correo electrónico o contraseña incorrectos"
MSG_EMAIL_REGISTRADO = "El correo electrónico ya se encuentra registrado"
MSG_PELICULA_CREADA = "Película creada con éxito"
MSG_PELICULA_MODIFICADA = "Película modificada con éxito"
MSG_PELICULA_ELIMINADA = "Película dada de baja con éxito"
MSG_PELICULA_NO_ENCONTRADA = "La película solicitada no fue encontrada"

# Campos modificables de una película
CAMPOS_PELICULA_ACTUALIZABLES = (
    "imdb_id",
    "titulo",
    "sinopsis",
    "duracion_min",
    "clasificacion",
    "poster_url",
    "fecha_estreno",
    "activa",
)

# Campos aceptados al crear y actualizar películas
CAMPOS_PELICULA = {
    "imdb_id",
    "titulo",
    "sinopsis",
    "duracion_min",
    "clasificacion",
    "poster_url",
    "fecha_estreno",
    "activa",
    "generos_ids",
}
CAMPOS_CREACION = CAMPOS_PELICULA - {"activa"}
CAMPOS_TEXTO_OPCIONALES = ("sinopsis", "clasificacion", "poster_url")

# Configuraciones de Paginación
LIMITE_PAGINACION_DEFECTO = 10

HORAS_MINIMAS_CANCELACION = 2

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "mkl389mkl389",
    "database": "cine_paradiso"
}