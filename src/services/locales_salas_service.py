from flask import request, Blueprint
from db import get_db_connection
from mysql.connector import IntegrityError
from src.db import execute, fetch_all, fetch_one

def obtener_locales():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, nombre, direccion, telefono FROM locales")
    locales = cursor.fetchall()
    cursor.close()
    conn.close()
    return locales

def obtener_salas():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Traemos las salas con el nombre del local y contamos las butacas para la "capacidad"
    query = """
        SELECT s.id, s.local_id, l.nombre AS local_nombre, s.nombre, COUNT(b.id) AS capacidad
        FROM salas s
        JOIN locales l ON s.local_id = l.id
        LEFT JOIN butacas b ON s.id = b.sala_id
        GROUP BY s.id, s.local_id, l.nombre, s.nombre
    """
    cursor.execute(query)
    salas = cursor.fetchall()
    cursor.close()
    conn.close()
    return salas

def crear_sala(local_id, nombre):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO salas (local_id, nombre) VALUES (%s, %s)",
            (local_id, nombre)
        )
        conn.commit()
        sala_id = cursor.lastrowid
        return {"id": sala_id, "local_id": local_id, "nombre": nombre}, None
    except Exception as e:
        conn.rollback()
        # Capturamos el error si ya existe una sala con ese nombre en ese local (constraint UNIQUE)
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def modificar_sala(sala_id, data):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    campos = []
    valores = []
    
    if 'local_id' in data:
        campos.append("local_id = %s")
        valores.append(data['local_id'])
    if 'nombre' in data:
        campos.append("nombre = %s")
        valores.append(data['nombre'])
        
    if not campos:
        return None, "No hay campos para actualizar"
        
    valores.append(sala_id)
    query = f"UPDATE salas SET {', '.join(campos)} WHERE id = %s"
    
    try:
        cursor.execute(query, tuple(valores))
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Sala no encontrada"
        return {"mensaje": "Sala actualizada exitosamente"}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()
