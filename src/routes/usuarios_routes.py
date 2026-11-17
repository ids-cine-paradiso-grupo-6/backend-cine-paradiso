from flask import Blueprint, request, jsonify
from src.validators.usuarios_validator import validar_token_sesion, validar_usuario_admin
from src.services.usuarios_service import obtener_usuario_por_token_sesion, modificar_perfil_service, listar_usuarios_service, crear_usuario_admin_service, obtener_usuario_id_service, modificar_usuario_admin_service, eliminar_usuario_id_service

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
def modificar_mi_perfil():
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "El body debe incluir nombre_completo y/o clave."}), 400

    campos_permitidos = {"nombre_completo", "clave"}
    if any(campo not in campos_permitidos for campo in data):
        return jsonify({"error": "Solo se pueden modificar nombre_completo y clave."}), 400

    datos_actualizados = {}
    if "nombre_completo" in data:
        nombre_nuevo = data["nombre_completo"]
        if not isinstance(nombre_nuevo, str) or not nombre_nuevo.strip() or len(nombre_nuevo.strip()) > 100:
            return jsonify({"error": "El nombre debe ser un texto no vacío de hasta 100 caracteres."}), 400
        datos_actualizados["nombre_completo"] = nombre_nuevo.strip()

    if "clave" in data:
        clave_nueva = data["clave"]
        if not isinstance(clave_nueva, str) or len(clave_nueva) < 6 or not clave_nueva.strip():
            return jsonify({"error": "La clave debe tener al menos 6 caracteres no vacíos."}), 400
        if len(clave_nueva.encode("utf-8")) > 72:
            return jsonify({"error": "La clave no puede superar los 72 bytes."}), 400
        datos_actualizados["clave"] = clave_nueva

    auth_header = request.headers.get("Authorization")

    resultado, status_code = modificar_perfil_service(auth_header, datos_actualizados)
    return jsonify(resultado), status_code

@usuarios_bp.route('/usuarios', methods=['GET'])
def listar_usuarios():
    error_validacion = validar_token_sesion()

    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    auth_header = request.headers.get("Authorization")

    resultado, status_code = listar_usuarios_service(auth_header)
    return jsonify(resultado), status_code

@usuarios_bp.route('/usuarios', methods=['POST'])
def crear_usuario_admin():
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]

    datos, error = validar_usuario_admin(request.get_json(silent=True))
    if error:
        return jsonify(error[0]), error[1]

    auth_header = request.headers.get("Authorization")
    resultado, status_code = crear_usuario_admin_service(auth_header, datos)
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

    datos, error = validar_usuario_admin(request.get_json(silent=True), parcial=True)
    if error:
        return jsonify(error[0]), error[1]

    resultado, status_code = modificar_usuario_admin_service(id, auth_header, datos)
    return jsonify(resultado), status_code
@usuarios_bp.route('/usuarios/<int:id>', methods=['DELETE'])
def eliminar_usuario_id(id):
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    auth_header = request.headers.get("Authorization")

    resultado, status_code = eliminar_usuario_id_service(id, auth_header)
    return jsonify(resultado), status_code
