from src.validators.common import (
    rechazar_campos,
    requerir_campos,
    requerir_json,
    validar_entero_positivo,
)


def validar_compra(data):
    requerir_json(data)
    permitidos = ["id_funcion", "butacas", "servicios"]
    rechazar_campos(data, permitidos)
    requerir_campos(data, ["id_funcion", "butacas"])

    id_funcion = validar_entero_positivo(data["id_funcion"], "id_funcion")

    butacas = data["butacas"]
    if not isinstance(butacas, list) or len(butacas) == 0:
        raise ValueError("El campo 'butacas' debe ser una lista no vacía")

    butacas_limpias = []
    for b in butacas:
        butacas_limpias.append(validar_entero_positivo(b, "butacas"))

    if len(set(butacas_limpias)) != len(butacas_limpias):
        raise ValueError("Hay butacas repetidas")

    servicios = data.get("servicios", [])
    if not isinstance(servicios, list):
        raise ValueError("El campo 'servicios' debe ser una lista")

    servicios_limpios = []
    for s in servicios:
        if not isinstance(s, dict) or "id_servicio" not in s or "cantidad" not in s:
            raise ValueError("Cada servicio debe tener 'id_servicio' y 'cantidad'")
        id_servicio = validar_entero_positivo(s["id_servicio"], "id_servicio")
        cantidad = validar_entero_positivo(s["cantidad"], "cantidad")
        servicios_limpios.append({"id_servicio": id_servicio, "cantidad": cantidad})

    return {
        "id_funcion": id_funcion,
        "butacas": butacas_limpias,
        "servicios": servicios_limpios,
    }


def validar_estado_compra(data):
    requerir_json(data)
    rechazar_campos(data, ["estado"])
    requerir_campos(data, ["estado"])
    if data["estado"] != "cancelada":
        raise ValueError("Solo se permite el estado 'cancelada'")
    return "cancelada"


def validar_qr(data):
    requerir_json(data)
    rechazar_campos(data, ["codigo_qr"])
    requerir_campos(data, ["codigo_qr"])
    codigo = data["codigo_qr"]
    if not isinstance(codigo, str) or not codigo.strip():
        raise ValueError("El código QR no puede estar vacío")
    return {"codigo_qr": codigo.strip()}