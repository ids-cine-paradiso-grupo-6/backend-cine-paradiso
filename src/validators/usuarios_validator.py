from flask import request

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
