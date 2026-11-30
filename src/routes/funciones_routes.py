from flask import Blueprint, request, jsonify
from src.validators.funciones_validator import validar_funcion_post, validar_funcion_patch, validar_bloqueo
from src.services.funciones_service import (
    obtener_funciones,
    obtener_funcion_por_id,
    obtener_butacas_funcion,
    bloquear_butacas,
    liberar_bloqueo,
    crear_funcion,
    modificar_funcion,
    eliminar_funcion
)
from src.services.compras_service import obtener_usuario_por_token

funciones_bp = Blueprint('funciones', __name__)


def _usuario_desde_token():
    """Devuelve el id del usuario según el Bearer token, o None si no hay
    token o es inválido."""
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


@funciones_bp.route('/funciones', methods=['GET'])
def get_funciones():
    local_id = request.args.get('local_id', type=int)
    funciones = obtener_funciones(local_id=local_id)
    return jsonify(funciones), 200

@funciones_bp.route('/funciones/<int:id>', methods=['GET'])
def get_funciones_id(id):
    funcion = obtener_funcion_por_id(id)
    if not funcion:
        return jsonify({"error": "Función no encontrada"}), 404
    return jsonify(funcion), 200

@funciones_bp.route('/funciones/<int:id>/butacas', methods=['GET'])
def get_butacas_funciones(id):
    butacas, error = obtener_butacas_funcion(id)
    if error:
        return jsonify({"error": error}), 404
    return jsonify(butacas), 200

@funciones_bp.route('/funciones/<int:id>/bloqueos', methods=['POST'])
def post_bloqueos(id):
    data = request.get_json()
    errores = validar_bloqueo(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    # El usuario sale del token (el mismo que después usa POST /compras).
    # Si no hay token, se mantiene el comportamiento anterior.
    usuario_id = _usuario_desde_token()
    if usuario_id is None:
        usuario_id = data.get('usuario_id', 1)
    
    resultado, error = bloquear_butacas(id, usuario_id, data['butacas_ids'])
    if error:
        return jsonify({"error": error}), 409
        
    return jsonify(resultado), 201

@funciones_bp.route('/funciones/<int:id>/bloqueos', methods=['DELETE'])
def eliminar_bloqueos(id):
    # usuario_id desde el token; si no hay, desde query string (comportamiento anterior)
    usuario_id = _usuario_desde_token()
    if usuario_id is None:
        usuario_id = request.args.get('usuario_id', 1, type=int)
    
    exito, error = liberar_bloqueo(usuario_id, id)
    if not exito:
        return jsonify({"error": "No se pudo liberar el bloqueo"}), 400
        
    return jsonify({"mensaje": "Bloqueo liberado con éxito"}), 200

@funciones_bp.route('/funciones', methods=['POST'])
def post_funciones():
    data = request.get_json()
    errores = validar_funcion_post(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    nueva_funcion, error = crear_funcion(data)
    if error:
        return jsonify({"error": "Error al crear la función (verificá que la sala no esté ocupada en ese horario)."}), 409
        
    return jsonify(nueva_funcion), 201

@funciones_bp.route('/funciones/<int:id>', methods=['PATCH'])
def modificar_funciones(id):
    data = request.get_json()
    errores = validar_funcion_patch(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    resultado, error = modificar_funcion(id, data)
    if error:
        if "no encontrada" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "Error al actualizar la función."}), 409
        
    return jsonify(resultado), 200

@funciones_bp.route('/funciones/<int:id>', methods=['DELETE'])
def eliminar_funciones(id):
    exito, error = eliminar_funcion(id)
    if not exito:
        if "no encontrada" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "No se puede dar de baja la función."}), 409
        
    return jsonify({"mensaje": "Función dada de baja exitosamente"}), 200