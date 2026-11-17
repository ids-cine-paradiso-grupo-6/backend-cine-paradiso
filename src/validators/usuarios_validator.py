from flask import request

ROLES_VALIDOS = {"admin", "cliente"}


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


def validar_usuario_admin(data, parcial=False):
    if not isinstance(data, dict):
        return None, ({"error": "El body debe ser un objeto JSON."}, 400)

    campos_permitidos = {"nombre_completo", "email", "rol", "clave"}
    if any(campo not in campos_permitidos for campo in data):
        return None, ({"error": "El body contiene campos no permitidos."}, 400)

    datos = {}
    campos_obligatorios = set() if parcial else campos_permitidos

    for campo, max_largo in (("nombre_completo", 100), ("email", 200), ("rol", 100)):
        valor = data.get(campo)
        if valor is None and parcial:
            continue
        if not isinstance(valor, str) or not valor.strip():
            if campo in campos_obligatorios:
                return None, ({"error": f"El campo '{campo}' es obligatorio."}, 400)
            return None, ({"error": f"El campo '{campo}' debe ser un texto no vacío."}, 400)
        valor = valor.strip()
        if len(valor) > max_largo:
            return None, ({"error": f"El campo '{campo}' admite hasta {max_largo} caracteres."}, 400)
        datos[campo] = valor

    if "rol" in datos and datos["rol"] not in ROLES_VALIDOS:
        return None, ({"error": "El rol debe ser 'admin' o 'cliente'."}, 400)

    clave = data.get("clave")
    if clave is not None and clave != "":
        if not isinstance(clave, str) or len(clave) < 6 or not clave.strip():
            return None, ({"error": "La clave debe tener al menos 6 caracteres no vacíos."}, 400)
        if len(clave.encode("utf-8")) > 72:
            return None, ({"error": "La clave no puede superar los 72 bytes."}, 400)
        datos["clave"] = clave
    elif "clave" in campos_obligatorios:
        return None, ({"error": "El campo 'clave' es obligatorio."}, 400)

    if parcial and not datos:
        return None, ({"error": "Debes enviar al menos un campo para actualizar."}, 400)

    return datos, None