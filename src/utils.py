from datetime import datetime


def error(code, message, description, status):
    return {
        "errors": [{
            "code": code,
            "message": message,
            "level": "error",
            "description": description,
        }]
    }, status


def limpiar_fecha(valor):
    if isinstance(valor, datetime):
        return valor.strftime("%Y-%m-%d %H:%M:%S")
    return valor


def limpiar_registro(registro):
    if not registro:
        return registro
    resultado = {}
    for clave, valor in registro.items():
        resultado[clave] = limpiar_fecha(valor)
    return resultado


def limpiar_registros(registros):
    if not registros:
        return []
    return [limpiar_registro(r) for r in registros]


def parsear_id(valor):
    try:
        numero = int(valor)
    except (ValueError, TypeError):
        raise ValueError("El id debe ser un entero")
    if numero <= 0:
        raise ValueError("El id debe ser un entero positivo")
    return numero


def parsear_paginacion(args):
    try:
        limit = int(args.get("_limit", 10))
        offset = int(args.get("_offset", 0))
    except (ValueError, TypeError):
        raise ValueError("_limit y _offset deben ser enteros")
    if limit < 1 or limit > 100:
        raise ValueError("_limit debe estar entre 1 y 100")
    if offset < 0:
        raise ValueError("_offset debe ser mayor o igual a cero")
    return limit, offset


def generar_qr(id_compra, id_entrada):
    return f"CP-{id_compra}-{id_entrada}"