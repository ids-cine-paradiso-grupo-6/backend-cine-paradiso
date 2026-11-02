def validar_sala_post(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON con 'local_id' y 'nombre'"]
    
    if 'local_id' not in data or not isinstance(data['local_id'], int):
        errores.append("El campo 'local_id' es obligatorio y debe ser un número entero.")
        
    if 'nombre' not in data or not isinstance(data['nombre'], str) or not data['nombre'].strip():
        errores.append("El campo 'nombre' es obligatorio y no puede estar vacío.")
        
    return errores

def validar_sala_patch(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON para actualizar."]
    
    if 'local_id' in data and not isinstance(data['local_id'], int):
        errores.append("Si se envía 'local_id', debe ser un número entero.")
        
    if 'nombre' in data and (not isinstance(data['nombre'], str) or not data['nombre'].strip()):
        errores.append("Si se envía 'nombre', no puede estar vacío.")
        
    return errores
