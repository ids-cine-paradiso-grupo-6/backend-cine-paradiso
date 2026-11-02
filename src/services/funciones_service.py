from flask import request, Blueprint
from db import get_db_connection
from mysql.connector import IntegrityError
from src.db import execute, fetch_all, fetch_one

def obtener_funciones():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT f.id, f.sala_id, s.nombre AS sala_nombre, l.nombre AS local_nombre,
               f.pelicula_id, p.titulo AS pelicula_titulo, p.duracion_min, p.poster_url,
               f.fecha_hora, f.precio, f.idioma
        FROM funciones f
        JOIN salas s ON f.sala_id = s.id
        JOIN locales l ON s.local_id = l.id
        JOIN peliculas p ON f.pelicula_id = p.id
    """
    cursor.execute(query)
    funciones = cursor.fetchall()
    cursor.close()
    conn.close()
    return funciones

def obtener_funcion_por_id(funcion_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT f.id, f.sala_id, s.nombre AS sala_nombre, l.nombre AS local_nombre,
               f.pelicula_id, p.titulo AS pelicula_titulo, p.duracion_min, p.poster_url,
               f.fecha_hora, f.precio, f.idioma
        FROM funciones f
        JOIN salas s ON f.sala_id = s.id
        JOIN locales l ON s.local_id = l.id
        JOIN peliculas p ON f.pelicula_id = p.id
        WHERE f.id = %s
    """
    cursor.execute(query, (funcion_id,))
    funcion = cursor.fetchone()
    cursor.close()
    conn.close()
    return funcion

def obtener_butacas_funcion(funcion_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # 1. Obtenemos la sala asociada a la función
    cursor.execute("SELECT sala_id FROM funciones WHERE id = %s", (funcion_id,))
    res = cursor.fetchone()
    if not res:
        cursor.close()
        conn.close()
        return None, "Función no encontrada"
        
    sala_id = res['sala_id']
    
    # 2. Se lista todas las butacas de la sala y verificamos si ya están ocupadas en esta función
    # (Una butaca está ocupada si figura en la tabla 'entradas' para esa función, o en una reserva activa/confirmada)
    query = """
        SELECT b.id, b.fila, b.numero,
               CASE 
                   WHEN e.id IS NOT NULL THEN 'ocupada'
                   ELSE 'libre'
               END AS estado
        FROM butacas b
        LEFT JOIN entradas e ON b.id = e.butaca_id AND e.funcion_id = %s
        WHERE b.sala_id = %s
        ORDER BY b.fila, b.numero
    """
    cursor.execute(query, (funcion_id, sala_id))
    butacas = cursor.fetchall()
    cursor.close()
    conn.close()
    return butacas, None

def bloquear_butacas(funcion_id, usuario_id, butacas_ids):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Verificar si alguna butaca ya está ocupada
        format_strings = ','.join(['%s'] * len(butacas_ids))
        cursor.execute(f"""
            SELECT butaca_id FROM entradas 
            WHERE funcion_id = %s AND butaca_id IN ({format_strings})
        """, [funcion_id] + butacas_ids)
        
        ocupadas = cursor.fetchall()
        if ocupadas:
            return None, "Una o más de las butacas seleccionadas ya están ocupadas."
            
        # Se obtiene el precio de la función para calcular el total temporal
        cursor.execute("SELECT precio FROM funciones WHERE id = %s", (funcion_id,))
        fun = cursor.fetchone()
        if not fun:
            return None, "Función no encontrada"
            
        total = fun['precio'] * len(butacas_ids)
        
        # Se crea la reserva temporal (pendiente)
        cursor.execute("""
            INSERT INTO reservas (usuario_id, funcion_id, total, estado)
            VALUES (%s, %s, %s, 'pendiente')
        """, (usuario_id, funcion_id, total))
        reserva_id = cursor.lastrowid
        
        # Se crea las entradas asociadas a la reserva (bloqueando las butacas)
        for b_id in butacas_ids:
            cursor.execute("""
                INSERT INTO entradas (reserva_id, funcion_id, butaca_id)
                VALUES (%s, %s, %s)
            """, (reserva_id, funcion_id, b_id))
            
        conn.commit()
        return {"reserva_id": reserva_id, "mensaje": "Butacas bloqueadas temporalmente por 5 minutos"}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def liberar_bloqueo(usuario_id, funcion_id):
    # Cancela/elimina la reserva pendiente del usuario para esa función
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            DELETE FROM reservas 
            WHERE usuario_id = %s AND funcion_id = %s AND estado = 'pendiente'
        """, (usuario_id, funcion_id))
        conn.commit()
        return True, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()

def crear_funcion(data):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        query = """
            INSERT INTO funciones (sala_id, pelicula_id, fecha_hora, precio, idioma)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data['sala_id'],
            data['pelicula_id'],
            data['fecha_hora'],
            data['precio'],
            data.get('idioma', 'Español')
        ))
        conn.commit()
        funcion_id = cursor.lastrowid
        return {"id": funcion_id, **data}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def modificar_funcion(funcion_id, data):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    campos = []
    valores = []
    
    for campo in ['sala_id', 'pelicula_id', 'fecha_hora', 'precio', 'idioma']:
        if campo in data:
            campos.append(f"{campo} = %s")
            valores.append(data[campo])
            
    if not campos:
        return None, "No hay campos para actualizar"
        
    valores.append(funcion_id)
    query = f"UPDATE funciones SET {', '.join(campos)} WHERE id = %s"
    
    try:
        cursor.execute(query, tuple(valores))
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Función no encontrada"
        return {"mensaje": "Función actualizada exitosamente"}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def eliminar_funcion(funcion_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM funciones WHERE id = %s", (funcion_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, "Función no encontrada"
        return True, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
