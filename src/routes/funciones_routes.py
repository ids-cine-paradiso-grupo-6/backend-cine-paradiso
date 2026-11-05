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

funciones_bp = Blueprint('funciones', __name__)

@funciones_bp.route('/funciones', methods=['GET'])
def get_funciones():
    funciones = obtener_funciones()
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
        
    usuario_id = data.get('usuario_id', 1)
    
    resultado, error = bloquear_butacas(id, usuario_id, data['butacas_ids'])
    if error:
        return jsonify({"error": error}), 409
        
    return jsonify(resultado), 201

@funciones_bp.route('/funciones/<int:id>/bloqueos', methods=['DELETE'])
def eliminar_bloqueos(id):
    # usuario_id desde la sesión / token
    usuario_id = request.args.get('usuario_id', 1, type=int) # O de la sesión
    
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
