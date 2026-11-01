from datetime import datetime

def validar_funcion_post(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON."]
        
    if 'sala_id' not in data or not isinstance(data['sala_id'], int):
        errores.append("El campo 'sala_id' es obligatorio y debe ser un número entero.")
        
    if 'pelicula_id' not in data or not isinstance(data['pelicula_id'], int):
        errores.append("El campo 'pelicula_id' es obligatorio y debe ser un número entero.")
        
    if 'fecha_hora' not in data or not isinstance(data['fecha_hora'], str):
        errores.append("El campo 'fecha_hora' es obligatorio (formato esperado: 'YYYY-MM-DD HH:MM:SS').")
    else:
        try:
            datetime.strptime(data['fecha_hora'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            errores.append("El formato de 'fecha_hora' debe ser 'YYYY-MM-DD HH:MM:SS'.")
            
    if 'precio' not in data or not isinstance(data['precio'], (int, float)) or data['precio'] < 0:
        errores.append("El campo 'precio' es obligatorio y debe ser un número mayor o igual a 0.")
        
    return errores

def validar_funcion_patch(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON para actualizar."]
        
    if 'sala_id' in data and not isinstance(data['sala_id'], int):
        errores.append("El 'sala_id' debe ser un número entero.")
        
    if 'pelicula_id' in data and not isinstance(data['pelicula_id'], int):
        errores.append("El 'pelicula_id' debe ser un número entero.")
        
    if 'fecha_hora' in data:
        try:
            datetime.strptime(data['fecha_hora'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            errores.append("El formato de 'fecha_hora' debe ser 'YYYY-MM-DD HH:MM:SS'.")
            
    if 'precio' in data and (not isinstance(data['precio'], (int, float)) or data['precio'] < 0):
        errores.append("El 'precio' debe ser un número mayor o igual a 0.")
        
    return errores

def validar_bloqueo(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON con las butacas."]
        
    if 'butacas_ids' not in data or not isinstance(data['butacas_ids'], list) or not data['butacas_ids']:
        errores.append("Se debe enviar una lista 'butacas_ids' con al menos una butaca.")
    elif not all(isinstance(b_id, int) for b_id in data['butacas_ids']):
        errores.append("Todos los elementos de 'butacas_ids' deben ser enteros.")
        
    return errores
