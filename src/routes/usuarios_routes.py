from flask import Blueprint, request, jsonify
from src.validators.usuarios_validator import validar_usuario_post, validar_usuario_patch
from src.services.usuarios_service import (
    obtener_usuarios,
    obtener_usuario_por_id,
    crear_usuario,
    modificar_usuario,
    eliminar_usuario
)

usuarios_bp = Blueprint('usuarios', __name__)

# RUTAS DEL USUARIO LOGUEADO (/me)

@usuarios_bp.route('/usuarios/me', methods=['GET'])
def get_perfil_me():
    # usuario_id = obtener_id_del_token() 
    usuario_id = request.args.get('user_id', 1, type=int) # Mockeo temporal para probar
    
    usuario = obtener_usuario_por_id(usuario_id)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404
    return jsonify(usuario), 200

@usuarios_bp.route('/usuarios/me', methods=['PATCH'])
def patch_perfil_me():
    usuario_id = request.args.get('user_id', 1, type=int)
    
    data = request.get_json()
    errores = validar_usuario_patch(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    resultado, error = modificar_usuario(usuario_id, data)
    if error:
        return jsonify({"error": "Error al actualizar. Verifica que el email no esté en uso."}), 409
        
    return jsonify(resultado), 200


# RUTAS DE ADMINISTRACIÓN

@usuarios_bp.route('/usuarios', methods=['GET'])
def get_usuarios():
    usuarios = obtener_usuarios()
    return jsonify(usuarios), 200

@usuarios_bp.route('/usuarios/<int:id>', methods=['GET'])
def get_usuario_detalle(id):
    usuario = obtener_usuario_por_id(id)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404
    return jsonify(usuario), 200

@usuarios_bp.route('/usuarios', methods=['POST'])
def post_usuario():
    data = request.get_json()
    errores = validar_usuario_post(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    nuevo_usuario, error = crear_usuario(data)
    if error:
        return jsonify({"error": "Error al crear el usuario. El email ya podría estar registrado."}), 409
        
    return jsonify(nuevo_usuario), 201

@usuarios_bp.route('/usuarios/<int:id>', methods=['PATCH'])
def patch_usuario(id):
    data = request.get_json()
    errores = validar_usuario_patch(data)
    if errores:
        return jsonify({"errores": errores}), 400
        
    resultado, error = modificar_usuario(id, data)
    if error:
        if "no encontrado" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "Error al modificar el usuario. El email podría estar en uso."}), 409
        
    return jsonify(resultado), 200

@usuarios_bp.route('/usuarios/<int:id>', methods=['DELETE'])
def delete_usuario(id):
    exito, error = eliminar_usuario(id)
    if not exito:
        if "no encontrado" in error:
            return jsonify({"error": error}), 404
        return jsonify({"error": "No se puede eliminar el usuario porque tiene reservas asociadas."}), 409
        
    return jsonify({"mensaje": "Usuario eliminado exitosamente"}), 200