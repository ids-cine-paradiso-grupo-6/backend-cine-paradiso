from flask import Blueprint, request, jsonify
from src.validators.servicios_validator import validar_servicio_post, validar_servicio_patch
from src.services.servicios_service import (
    obtener_servicios,
    crear_servicio,
    modificar_servicio,
    eliminar_servicio
)

servicios_bp = Blueprint('servicios', __name__)

@servicios_bp.route('/servicios', methods=['GET'])
def get_servicios():
    servicios = obtener_servicios()
    return jsonify(servicios), 200

@servicios_bp.route('/servicios', methods=['POST'])
def post_servicios():
    data = request.get_json()
    
    errores = validar_servicio_post(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    nuevo_servicio, error = crear_servicio(data)
    if error:
        return jsonify({"error": "Error al crear el servicio o el nombre ya existe."}), 409
        
    return jsonify(nuevo_servicio), 201

@servicios_bp.route('/servicios/<int:id>', methods=['PATCH'])
def patch_servicios(id):
    data = request.get_json()
    
    errores = validar_servicio_patch(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    resultado, error = modificar_servicio(id, data)
    if error:
        if "no encontrado" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "Error al modificar el servicio (verificá que el nombre no esté duplicado)."}), 409
        
    return jsonify(resultado), 200

@servicios_bp.route('/servicios/<int:id>', methods=['DELETE'])
def delete_servicios(id):
    exito, error = eliminar_servicio(id)
    if not exito:
        if "no encontrado" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "No se puede dar de baja el servicio porque está vinculado a reservas existentes."}), 409
        
    return jsonify({"mensaje": "Servicio eliminado exitosamente"}), 200
