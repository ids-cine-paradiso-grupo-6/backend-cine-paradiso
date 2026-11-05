from flask import Blueprint, request, jsonify
from src.validators.usuarios_validator import validar_token_sesion
from src.services.usuarios_service import obtener_usuario_por_token_sesion, cambiar_nombre, listar_usuarios_service, obtener_usuario_id_service, modificar_rol_usuarios_service, eliminar_usuario_id_service

usuarios_bp = Blueprint('usuarios', __name__)

@usuarios_bp.route('/usuarios/me', methods=['GET'])
def obtener_mi_perfil():
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    auth_header = request.headers.get("Authorization")

    resultado, status_code = obtener_usuario_por_token_sesion(auth_header)
    return jsonify(resultado), status_code

@usuarios_bp.route('/usuarios/me', methods=['PATCH'])
def madificar_mi_perfil():
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "El body debe ser un JSON con la clave nombre_completo"}), 400
    
    nombre_nuevo = data.get("nombre_completo")
    if not isinstance(nombre_nuevo, str) or not nombre_nuevo.strip():
        return jsonify({"error": "No ingresaste tu nuevo nombre"}), 400
    
    nombre_actualizado = nombre_nuevo.strip()
    auth_header = request.headers.get("Authorization")

    resultado, status_code = cambiar_nombre(auth_header, nombre_actualizado)
    return jsonify(resultado), status_code

@usuarios_bp.route('/usuarios', methods=['GET'])
def listar_usuarios():
    error_validacion = validar_token_sesion()

    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    auth_header = request.headers.get("Authorization")

    resultado, status_code = listar_usuarios_service(auth_header)
    return jsonify(resultado), status_code

@usuarios_bp.route('/usuarios/<int:id>', methods=['GET'])
def obtener_usuario_id(id):
    error_validacion = validar_token_sesion()
    if error_validacion:
            return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    auth_header = request.headers.get("Authorization")

    resultado, status_code = obtener_usuario_id_service(auth_header, id)
    return jsonify(resultado), status_code

@usuarios_bp.route('/usuarios/<int:id>', methods=['PATCH'])
def modificar_rol_usuario(id):
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    auth_header = request.headers.get("Authorization")

    data_ingresada = request.get_json(silent=True)
    if not isinstance(data_ingresada, dict):
        return jsonify({"error": "El body debe ser un JSON con la clave rol"}), 400
    
    rol_ingresado = data_ingresada.get("rol")
    if not isinstance(rol_ingresado, str) or not rol_ingresado.strip():
            return jsonify({"error": "No ingresaste el nuevo rol"}), 400
    
    if rol_ingresado != "admin" and rol_ingresado != "cliente":
         return jsonify({"error": "Debes ingresar como rol 'admin' o 'cliente'"}), 400
    
    resultado, status_code = modificar_rol_usuarios_service(id, auth_header, rol_ingresado)
    return jsonify(resultado), status_code
@usuarios_bp.route('/usuarios/<int:id>', methods=['DELETE'])
def eliminar_usuario_id(id):
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    auth_header = request.headers.get("Authorization")

    resultado, status_code = eliminar_usuario_id_service(id, auth_header)
    return jsonify(resultado), status_code
