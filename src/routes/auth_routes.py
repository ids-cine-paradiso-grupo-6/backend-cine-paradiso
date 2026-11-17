from flask import Blueprint, request, jsonify, redirect, url_for, render_template, session
from src.validators.auth_validator import validar_registro, validar_login, validar_recuperar_clave, validar_restablecer_clave, validar_token_sesion
from src.services.auth_service import crear_cliente_service, confirmar_cuenta_service, login_usuario_service, recuperar_clave_service, restablecer_clave_service, cerrar_sesion_usuario

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/registro', methods=['POST'])
def registro():
    data = request.get_json()

    error_validacion = validar_registro(data)
    if error_validacion:
        return jsonify(error_validacion[0]), error_validacion[1]

    resultado, status_code = crear_cliente_service(data) 
    return jsonify(resultado), status_code

@auth_bp.route('/confirmar-cuenta', methods=['POST', 'GET'])
def confirmar_cuenta():
    token = request.args.get("token")
    if not token and request.is_json:
        data = request.get_json()
        token = data.get("token") if data else None

    if not token:
        return jsonify({"error": "No se proporcionó un token de verificación."}), 400

    resultado, status_code = confirmar_cuenta_service(token)
    return jsonify(resultado), status_code

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    error_validacion = validar_login(data)
    if error_validacion:
        return jsonify(error_validacion[0]), error_validacion[1]

    resultado, status_code = login_usuario_service(data)
    return jsonify(resultado), status_code

@auth_bp.route('/logout', methods=['POST'])
def logout():
    error_validacion = validar_token_sesion()
    if error_validacion:
        return jsonify({"error": error_validacion["error"]}), error_validacion["status"]
    
    auth_header = request.headers.get("Authorization")

    resultado, status_code = cerrar_sesion_usuario(auth_header)
    return jsonify(resultado), status_code

@auth_bp.route('/recuperar-clave', methods=['POST'])
def recuperar_clave():
    data = request.get_json()
    
    error_validacion = validar_recuperar_clave(data)
    if error_validacion:
        return jsonify(error_validacion[0]), error_validacion[1]

    resultado, status_code = recuperar_clave_service(data)
    return jsonify(resultado), status_code


@auth_bp.route('/restablecer-clave', methods=['POST', 'GET'])
def restablecer_clave():
    if request.method == 'GET':
        token = request.args.get("token")
        if not token:
            return jsonify({"error": "No se proporcionó un token."}), 400
        
        return jsonify({
            "message": "Token recibido correctamente. Envía una petición POST con tu 'token' y 'nueva_clave' para actualizarla."
        }), 200

    if request.method == 'POST':
        data = request.get_json()
        
        error_validacion = validar_restablecer_clave(data)
        if error_validacion:
            return jsonify(error_validacion[0]), error_validacion[1]

        resultado, status_code = restablecer_clave_service(data)
        return jsonify(resultado), status_code