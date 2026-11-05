TIPOS_VALIDOS = ['comida', 'bebida', 'estacionamiento', 'vip', 'otro']

def validar_servicio_post(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON."]
        
    if 'nombre' not in data or not isinstance(data['nombre'], str) or not data['nombre'].strip():
        errores.append("El campo 'nombre' es obligatorio y no puede estar vacío.")
        
    if 'precio' not in data or not isinstance(data['precio'], (int, float)) or data['precio'] < 0:
        errores.append("El campo 'precio' es obligatorio y debe ser un número mayor o igual a 0.")
        
    if 'tipo' in data and data['tipo'] not in TIPOS_VALIDOS:
        errores.append(f"El tipo debe ser uno de los siguientes: {', '.join(TIPOS_VALIDOS)}")
        
    return errores

def validar_servicio_patch(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON para actualizar."]
        
    if 'nombre' in data and (not isinstance(data['nombre'], str) or not data['nombre'].strip()):
        errores.append("El 'nombre' no puede estar vacío.")
        
    if 'precio' in data and (not isinstance(data['precio'], (int, float)) or data['precio'] < 0):
        errores.append("El 'precio' debe ser un número mayor o igual a 0.")
        
    if 'tipo' in data and data['tipo'] not in TIPOS_VALIDOS:
        errores.append(f"El tipo debe ser uno de los siguientes: {', '.join(TIPOS_VALIDOS)}")
        
    if 'disponible' in data and not isinstance(data['disponible'], bool):
        errores.append("El campo 'disponible' debe ser un valor booleano (True/False).")
        
    return errores
