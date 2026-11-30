from db.db import obtener_conexion

# Minutos que dura un bloqueo temporal de butacas (reserva 'pendiente').
# Usa la columna reservas.expira_en que ya existe en el esquema.
MINUTOS_BLOQUEO = 10


def obtener_funciones(local_id=None):
    conn = obtener_conexion()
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
    params = []
    if local_id is not None:
        query += " WHERE s.local_id = %s"
        params.append(local_id)

    cursor.execute(query, tuple(params))
    funciones = cursor.fetchall()
    cursor.close()
    conn.close()
    return funciones

def obtener_funcion_por_id(funcion_id):
    conn = obtener_conexion()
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
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    
    cursor.execute("SELECT sala_id FROM funciones WHERE id = %s", (funcion_id,))
    res = cursor.fetchone()
    if not res:
        cursor.close()
        conn.close()
        return None, "Función no encontrada"
        
    sala_id = res['sala_id']
    
    # Una butaca cuenta como ocupada si tiene entrada, salvo que esa entrada
    # pertenezca a un bloqueo (reserva 'pendiente') que ya venció.
    query = """
        SELECT b.id, b.fila, b.numero,
               CASE 
                   WHEN e.id IS NOT NULL
                        AND NOT (r.estado = 'pendiente'
                                 AND r.expira_en IS NOT NULL
                                 AND r.expira_en < NOW())
                   THEN 'ocupada'
                   ELSE 'libre'
               END AS estado
        FROM butacas b
        LEFT JOIN entradas e ON b.id = e.butaca_id AND e.funcion_id = %s
        LEFT JOIN reservas r ON r.id = e.reserva_id
        WHERE b.sala_id = %s
        ORDER BY b.fila, b.numero
    """
    cursor.execute(query, (funcion_id, sala_id))
    butacas = cursor.fetchall()
    cursor.close()
    conn.close()
    return butacas, None

def liberar_bloqueos_expirados(cursor, funcion_id=None):
    """Borra los bloqueos (reservas 'pendiente') vencidos, con sus entradas y
    servicios, usando el cursor/transacción recibido (no hace commit).
    Si funcion_id es None, limpia los de todas las funciones."""
    filtro_r = ""
    filtro_plano = ""
    params = ()
    if funcion_id is not None:
        filtro_r = " AND r.funcion_id = %s"
        filtro_plano = " AND funcion_id = %s"
        params = (funcion_id,)

    cursor.execute(f"""
        DELETE e FROM entradas e
        JOIN reservas r ON r.id = e.reserva_id
        WHERE r.estado = 'pendiente'
          AND r.expira_en IS NOT NULL
          AND r.expira_en < NOW(){filtro_r}
    """, params)
    cursor.execute(f"""
        DELETE rs FROM reserva_servicios rs
        JOIN reservas r ON r.id = rs.reserva_id
        WHERE r.estado = 'pendiente'
          AND r.expira_en IS NOT NULL
          AND r.expira_en < NOW(){filtro_r}
    """, params)
    cursor.execute(f"""
        DELETE FROM reservas
        WHERE estado = 'pendiente'
          AND expira_en IS NOT NULL
          AND expira_en < NOW(){filtro_plano}
    """, params)


def _liberar_pendiente_usuario(cursor, usuario_id, funcion_id):
    """Borra las reservas 'pendiente' del usuario para esa función (con sus
    entradas y servicios) dentro de la transacción actual (no hace commit)."""
    cursor.execute("""
        SELECT id FROM reservas
        WHERE usuario_id = %s AND funcion_id = %s AND estado = 'pendiente'
    """, (usuario_id, funcion_id))
    for fila in cursor.fetchall():
        reserva_id = fila['id']
        cursor.execute("DELETE FROM entradas WHERE reserva_id = %s", (reserva_id,))
        cursor.execute("DELETE FROM reserva_servicios WHERE reserva_id = %s", (reserva_id,))
        cursor.execute("DELETE FROM reservas WHERE id = %s", (reserva_id,))


def bloquear_butacas(funcion_id, usuario_id, butacas_ids):
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    try:
        # 1) Limpiar bloqueos vencidos de esta función
        liberar_bloqueos_expirados(cursor, funcion_id)

        # 2) Si el mismo usuario ya tenía un bloqueo para esta función
        #    (ej: volvió atrás y eligió otras butacas), se libera primero.
        _liberar_pendiente_usuario(cursor, usuario_id, funcion_id)

        format_strings = ','.join(['%s'] * len(butacas_ids))
        cursor.execute(f"""
            SELECT butaca_id FROM entradas 
            WHERE funcion_id = %s AND butaca_id IN ({format_strings})
        """, [funcion_id] + butacas_ids)
        
        ocupadas = cursor.fetchall()
        if ocupadas:
            conn.rollback()
            return None, "Una o más de las butacas seleccionadas ya están ocupadas."
            
        cursor.execute("SELECT precio FROM funciones WHERE id = %s", (funcion_id,))
        fun = cursor.fetchone()
        if not fun:
            conn.rollback()
            return None, "Función no encontrada"
            
        total = fun['precio'] * len(butacas_ids)
        
        cursor.execute("""
            INSERT INTO reservas (usuario_id, funcion_id, total, estado, expira_en)
            VALUES (%s, %s, %s, 'pendiente', DATE_ADD(NOW(), INTERVAL %s MINUTE))
        """, (usuario_id, funcion_id, total, MINUTOS_BLOQUEO))
        reserva_id = cursor.lastrowid
        
        for b_id in butacas_ids:
            cursor.execute("""
                INSERT INTO entradas (reserva_id, funcion_id, butaca_id, estado)
                VALUES (%s, %s, %s, 'reservada')
            """, (reserva_id, funcion_id, b_id))
            
        conn.commit()
        return {"reserva_id": reserva_id, "mensaje": "Butacas bloqueadas temporalmente"}, None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()

def liberar_bloqueo(usuario_id, funcion_id):
    """Cancela/elimina la reserva pendiente del usuario para esa función.
    Borra explícitamente las entradas y servicios asociados para evitar 
    que queden registros huérfanos bloqueando las butacas por el UNIQUE.
    """
    conn = obtener_conexion()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT id FROM reservas 
            WHERE usuario_id = %s AND funcion_id = %s AND estado = 'pendiente'
        """, (usuario_id, funcion_id))
        res = cursor.fetchone()
        
        if res:
            reserva_id = res['id']
            # Borramos las entradas asociadas para liberar el UNIQUE de butacas
            cursor.execute("DELETE FROM entradas WHERE reserva_id = %s", (reserva_id,))
            # Borramos servicios asociados por si acaso
            cursor.execute("DELETE FROM reserva_servicios WHERE reserva_id = %s", (reserva_id,))
            # Finalmente borramos la reserva
            cursor.execute("DELETE FROM reservas WHERE id = %s", (reserva_id,))
        
        conn.commit()
        return True, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()

def crear_funcion(data):
    conn = obtener_conexion()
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
    conn = obtener_conexion()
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
    conn = obtener_conexion()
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