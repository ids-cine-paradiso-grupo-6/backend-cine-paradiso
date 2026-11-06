from flask import jsonify, request

def validar_registro(data):
    if not data:
        return {"error": "No se proporcionaron datos en formato JSON."}, 400

    email = data.get("email")
    password = data.get("clave")
    nombre = data.get("nombre_completo")

    if not email or not password or not nombre:
        return {"error": "Los campos 'nombre_completo', 'email' y 'clave' son obligatorios."}, 400
    
    return None

def validar_login(data):
    if not data:
        return {"error": "No se proporcionaron datos en formato JSON."}, 400

    email = data.get("email")
    clave = data.get("clave")

    if not email or not isinstance(email, str) or not email.strip():
        return {"error": "El campo 'email' es obligatorio y debe ser un texto valido."}, 400

    if not clave or not isinstance(clave, str) or not clave.strip():
        return {"error": "El campo 'clave' es obligatorio."}, 400

    return None

def validar_recuperar_clave(data):
    if not data:
        return {"error": "No se proporcionaron datos en formato JSON."}, 400

    email = data.get("email")

    if not email or not isinstance(email, str) or not email.strip():
        return {"error": "El campo 'email' es obligatorio y debe ser un texto válido."}, 400

    return None


def validar_restablecer_clave(data):
    if not data:
        return {"error": "No se proporcionaron datos en formato JSON."}, 400

    token = data.get("token")
    nueva_clave = data.get("nueva_clave")

    if not token or not isinstance(token, str) or not token.strip():
        return {"error": "El campo 'token' es obligatorio."}, 400

    if not nueva_clave or not isinstance(nueva_clave, str) or not nueva_clave.strip():
        return {"error": "El campo 'nueva_clave' es obligatorio."}, 400

    return None

def validar_token_sesion():
    auth_header = request.headers.get('Authorization')

    if not auth_header:
        return {"error": "El encabezado de authorization es obligatorio.", "status": 401}

    try:
        tipo, token = auth_header.split(' ')
        if tipo.lower() != 'bearer' or not token:
            return {"error": "Formato de token invalido. Debe ser: Bearer <token>", "status": 401}
    except (ValueError, AttributeError):
        return {"error": "Formato de token invalido. Debe ser Bearer <token>", "status": 401}
    
    return None