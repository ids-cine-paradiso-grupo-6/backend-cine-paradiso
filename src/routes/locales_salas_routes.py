from flask import Blueprint, request, jsonify
from src.validators.locales_salas_validator import validar_sala_post, validar_sala_patch
from src.services.locales_salas_service import (
    obtener_locales, 
    obtener_salas, 
    crear_sala, 
    modificar_sala
)

locales_salas_bp = Blueprint('locales_salas', __name__)

@locales_salas_bp.route('/locales', methods=['GET'])
def get_locales():
    locales = obtener_locales()
    return jsonify(locales), 200

@locales_salas_bp.route('/salas', methods=['GET'])
def get_salas():
    salas = obtener_salas()
    return jsonify(salas), 200

@locales_salas_bp.route('/salas', methods=['POST'])
def post_salas():
    data = request.get_json()
    
    errores = validar_sala_post(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    nueva_sala, error = crear_sala(data['local_id'], data['nombre'])
    if error:
        return jsonify({"error": "Error al crear la sala o la sala ya existe en este local."}), 409
        
    return jsonify(nueva_sala), 201

@locales_salas_bp.route('/salas/<int:id>', methods=['PATCH'])
def patch_salas(id):
    data = request.get_json()
    
    errores = validar_sala_patch(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    resultado, error = modificar_sala(id, data)
    if error:
        if "Sala no encontrada" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "Error al modificar, verifica que los datos no estén duplicados."}), 409
        
    return jsonify(resultado), 200
