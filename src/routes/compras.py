from flask import Blueprint, jsonify, request
from mysql.connector import Error, IntegrityError

from src.services.compras_service import (
    cancelar_compra,
    crear_compra,
    listar_entradas_activas,
    listar_compras,
    listar_peliculas_vistas,
    obtener_compra,
    validar_codigo_qr,
    obtener_usuario_por_token,
)
from src.utils import error, limpiar_registro, limpiar_registros, parsear_id, parsear_paginacion
from src.validators.compras import validar_compra, validar_estado_compra, validar_qr

compras_bp = Blueprint("compras", __name__)


def _usuario_actual():
    """Devuelve el id del usuario autenticado según el Bearer token, o None."""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth[len("Bearer "):].strip()
    if not token:
        return None
    usuario = obtener_usuario_por_token(token)
    if usuario is None:
        return None
    return usuario["id"]


@compras_bp.route("/compras", methods=["POST"])
def post_compra():
    id_usuario = _usuario_actual()
    if id_usuario is None:
        return error("SIN_AUTENTICACION", "No autenticado", "Token inválido o ausente", 401)

    try:
        data = validar_compra(request.get_json(silent=True))
        compra = crear_compra(
            id_usuario,
            data["id_funcion"],
            data["butacas"],
            data["servicios"],
        )
        return jsonify(limpiar_registro(compra)), 201
    except ValueError as exc:
        return error("ERROR_VALIDACION", "Datos inválidos", str(exc), 400)
    except LookupError as exc:
        return error("RECURSO_NO_ENCONTRADO", "Recurso inexistente", str(exc), 404)
    except IntegrityError as exc:
        # 1062 = Duplicate entry. Traducir a 409 con mensaje claro para el usuario.
        if exc.errno == 1062:
            return error(
                "BUTACA_OCUPADA",
                "Butaca ya ocupada",
                "Una de las butacas seleccionadas ya fue comprada por otro usuario. Volvé a elegir tus butacas.",
                409,
            )
        return error("ERROR_BASE_DATOS", "Error de integridad", str(exc), 500)
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudo crear la compra", str(exc), 500)


@compras_bp.route("/compras", methods=["GET"])
def get_compras():
    id_usuario = _usuario_actual()
    if id_usuario is None:
        return error("SIN_AUTENTICACION", "No autenticado", "Token inválido o ausente", 401)

    try:
        limit, offset = parsear_paginacion(request.args)
        filas, total = listar_compras(id_usuario, limit, offset)
        if not filas:
            return "", 204
        return jsonify({
            "compras": limpiar_registros(filas),
            "total": total,
            "_limit": limit,
            "_offset": offset,
        }), 200
    except ValueError as exc:
        return error("ERROR_VALIDACION", "Parámetros inválidos", str(exc), 400)
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudieron consultar las compras", str(exc), 500)


@compras_bp.route("/compras/activas", methods=["GET"])
def get_entradas_activas():
    id_usuario = _usuario_actual()
    if id_usuario is None:
        return error("SIN_AUTENTICACION", "No autenticado", "Token inválido o ausente", 401)

    try:
        entradas = listar_entradas_activas(id_usuario)
        return jsonify(limpiar_registros(entradas)), 200
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudieron consultar las entradas activas", str(exc), 500)


@compras_bp.route("/compras/vistas", methods=["GET"])
def get_peliculas_vistas():
    id_usuario = _usuario_actual()
    if id_usuario is None:
        return error("SIN_AUTENTICACION", "No autenticado", "Token inválido o ausente", 401)

    try:
        peliculas = listar_peliculas_vistas(id_usuario)
        return jsonify(limpiar_registros(peliculas)), 200
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudieron consultar las películas vistas", str(exc), 500)


@compras_bp.route("/compras/<int:id_compra>", methods=["GET"])
def get_compra(id_compra):
    id_usuario = _usuario_actual()
    if id_usuario is None:
        return error("SIN_AUTENTICACION", "No autenticado", "Token inválido o ausente", 401)

    try:
        id_compra = parsear_id(id_compra)
        compra = obtener_compra(id_compra)
        if compra is None:
            return error("COMPRA_NO_ENCONTRADA", "Compra inexistente", "No existe una compra con ese id", 404)
        if compra["id_usuario"] != id_usuario:
            return error("SIN_PERMISOS", "Sin permisos", "La compra no pertenece al usuario", 403)
        return jsonify(limpiar_registro(compra)), 200
    except ValueError as exc:
        return error("ERROR_VALIDACION", "Identificador inválido", str(exc), 400)
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudo consultar la compra", str(exc), 500)


@compras_bp.route("/compras/<int:id_compra>/estado", methods=["PUT"])
def put_estado_compra(id_compra):
    id_usuario = _usuario_actual()
    if id_usuario is None:
        return error("SIN_AUTENTICACION", "No autenticado", "Token inválido o ausente", 401)

    try:
        id_compra = parsear_id(id_compra)
        validar_estado_compra(request.get_json(silent=True))
        compra = cancelar_compra(id_compra, id_usuario)
        return jsonify(limpiar_registro(compra)), 200
    except ValueError as exc:
        return error("ERROR_VALIDACION", "Solicitud inválida", str(exc), 400)
    except LookupError as exc:
        return error("COMPRA_NO_ENCONTRADA", "Compra inexistente", str(exc), 404)
    except PermissionError as exc:
        return error("SIN_PERMISOS", "Sin permisos", str(exc), 403)
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudo cancelar la compra", str(exc), 500)


@compras_bp.route("/compras/validar", methods=["POST"])
def post_validar_qr():
    try:
        data = validar_qr(request.get_json(silent=True))
        resultado = validar_codigo_qr(data["codigo_qr"])
        return jsonify(resultado), 200
    except ValueError as exc:
        return error("QR_INVALIDO", "QR inválido", str(exc), 409)
    except LookupError as exc:
        return error("QR_NO_ENCONTRADO", "QR inexistente", str(exc), 404)
    except Error as exc:
        return error("ERROR_BASE_DATOS", "No se pudo validar el QR", str(exc), 500)