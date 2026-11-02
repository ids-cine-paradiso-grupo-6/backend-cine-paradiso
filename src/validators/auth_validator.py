from flask import jsonify

def validar_registro(data):
    if not data:
        return {"error": "No se proporcionaron datos en formato JSON."}, 400

    email = data.get("email")
    password = data.get("clave")
    nombre = data.get("nombre_completo")

    if not email or not password or not nombre:
        return {"error": "Los campos 'nombre_completo', 'email' y 'clave' son obligatorios."}, 400
    
    return None