import re

ROLES_VALIDOS = ['cliente', 'admin']

def es_email_valido(email):
    # Regex recontra básica para validar formato de email
    patron = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(patron, email) is not None

def validar_usuario_post(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON."]
        
    if 'nombre_completo' not in data or not isinstance(data['nombre_completo'], str) or not data['nombre_completo'].strip():
        errores.append("El campo 'nombre_completo' es obligatorio y no puede estar vacío.")
        
    if 'email' not in data or not isinstance(data['email'], str) or not es_email_valido(data['email']):
        errores.append("El campo 'email' es obligatorio y debe tener un formato válido.")
        
    if 'clave' not in data or not isinstance(data['clave'], str) or len(data['clave']) < 6:
        errores.append("El campo 'clave' es obligatorio y debe tener al menos 6 caracteres.")
        
    if 'rol' in data and data['rol'] not in ROLES_VALIDOS:
        errores.append(f"El rol debe ser uno de los siguientes: {', '.join(ROLES_VALIDOS)}")
        
    return errores

def validar_usuario_patch(data):
    errores = []
    if not data:
        return ["Se requiere un cuerpo JSON para actualizar."]
        
    if 'nombre_completo' in data and (not isinstance(data['nombre_completo'], str) or not data['nombre_completo'].strip()):
        errores.append("El 'nombre_completo' no puede estar vacío.")
        
    if 'email' in data and (not isinstance(data['email'], str) or not es_email_valido(data['email'])):
        errores.append("El 'email' debe tener un formato válido.")
        
    if 'clave' in data and (not isinstance(data['clave'], str) or len(data['clave']) < 6):
        errores.append("La 'clave' debe tener al menos 6 caracteres.")
        
    if 'rol' in data and data['rol'] not in ROLES_VALIDOS:
        errores.append(f"El rol debe ser uno de los siguientes: {', '.join(ROLES_VALIDOS)}")
        
    return errores