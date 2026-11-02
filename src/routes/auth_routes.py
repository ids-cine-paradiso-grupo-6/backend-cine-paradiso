from flask import Blueprint, request, jsonify
from src.validators.auth_validator import validar_registro
from src.services.auth_service import crear_cliente_service

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/registro', methods=['POST'])
def registro():
    data = request.get_json()

    error_validacion = validar_registro(data)
    if error_validacion:
        return jsonify(error_validacion[0]), error_validacion[1]

    resultado, status_code = crear_cliente_service(data)
    
    return jsonify(resultado), status_code