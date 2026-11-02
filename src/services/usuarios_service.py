from flask import request, Blueprint
from src.constants import DB_CONFIG
from mysql.connector import IntegrityError
import werkzeug.security
import mysql.connector

def obtener_usuarios():
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre_completo, email, rol FROM usuarios")
    usuarios = cursor.fetchall()
    cursor.close()
    conn.close()
    return usuarios

def obtener_usuario_por_id(usuario_id):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre_completo, email, rol FROM usuarios WHERE id = %s", (usuario_id,))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    return usuario

def crear_usuario(data):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    try:
        clave = data['clave'] 
        rol = data.get('rol', 'cliente')
        
        query = """
            INSERT INTO usuarios (nombre_completo, email, clave, rol)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (data['nombre_completo'], data['email'], clave, rol))
        conn.commit()
        usuario_id = cursor.lastrowid
        
        return {"id": usuario_id, "nombre_completo": data['nombre_completo'], "email": data['email'], "rol": rol}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def modificar_usuario(usuario_id, data):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    
    campos = []
    valores = []
    
    for campo in ['nombre_completo', 'email', 'rol']:
        if campo in data:
            campos.append(f"{campo} = %s")
            valores.append(data[campo])
            
    if 'clave' in data:
        campos.append("clave = %s")
        valores.append(data['clave'])
            
    if not campos:
        return None, "No hay campos para actualizar"
        
    valores.append(usuario_id)
    query = f"UPDATE usuarios SET {', '.join(campos)} WHERE id = %s"
    
    try:
        cursor.execute(query, tuple(valores))
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Usuario no encontrado"
        return {"mensaje": "Usuario actualizado exitosamente"}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def eliminar_usuario(usuario_id):
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM usuarios WHERE id = %s", (usuario_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Usuario no encontrado"
        return True, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()