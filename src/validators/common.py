def requerir_json(data):
    if not isinstance(data, dict) or not data:
        raise ValueError("El cuerpo debe ser un objeto JSON no vacío")


def rechazar_campos(data, permitidos):
    desconocidos = set(data) - set(permitidos)
    if desconocidos:
        raise ValueError(f"Campos desconocidos: {', '.join(sorted(desconocidos))}")


def requerir_campos(data, campos):
    faltantes = []
    for c in campos:
        if c not in data:
            faltantes.append(c)
    if faltantes:
        raise ValueError(f"Faltan campos obligatorios: {', '.join(faltantes)}")


def validar_entero_positivo(valor, campo):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise ValueError(f"El campo '{campo}' debe ser un entero positivo")
    return valor