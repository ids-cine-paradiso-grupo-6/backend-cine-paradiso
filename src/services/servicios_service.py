from flask import request, Blueprint
from db import get_db_connection
from mysql.connector import IntegrityError
from src.db import execute, fetch_all, fetch_one

def obtener_servicios():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, descripcion, precio, tipo, disponible FROM servicios")
    servicios = cursor.fetchall()
    cursor.close()
    conn.close()
    return servicios

def crear_servicio(data):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO servicios (nombre, descripcion, precio, tipo, disponible)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data['nombre'],
            data.get('descripcion'),
            data['precio'],
            data.get('tipo', 'otro'),
            data.get('disponible', True)
        ))
        conn.commit()
        servicio_id = cursor.lastrowid
        return {"id": servicio_id, **data}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def modificar_servicio(servicio_id, data):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    campos = []
    valores = []
    
    for campo in ['nombre', 'descripcion', 'precio', 'tipo', 'disponible']:
        if campo in data:
            campos.append(f"{campo} = %s")
            valores.append(data[campo])
            
    if not campos:
        return None, "No hay campos para actualizar"
        
    valores.append(servicio_id)
    query = f"UPDATE servicios SET {', '.join(campos)} WHERE id = %s"
    
    try:
        cursor.execute(query, tuple(valores))
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Servicio no encontrado"
        return {"mensaje": "Servicio actualizado exitosamente"}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def eliminar_servicio(servicio_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM servicios WHERE id = %s", (servicio_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Servicio no encontrado"
        return True, None
    except Exception as e:
        conn.rollback()
        # Si se da un error de foreign key (ej: está asociado a una reserva), se lo atrapa
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
