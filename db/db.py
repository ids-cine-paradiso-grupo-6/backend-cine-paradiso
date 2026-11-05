import os
import mysql.connector
from mysql.connector import Error

def obtener_conexion():
    try:
        conexion = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "cine_paradiso"),
        )
        if conexion.is_connected():
            return conexion
    except Error as error:
        print(f"Error al conectar con la base de datos: {error}")
        return None

def ejecutar_consulta(consulta, parametros=None, return_id=False):
    conexion = obtener_conexion()
    if not conexion:
        return None
    
    cursor = None
    try:
        
        cursor = conexion.cursor(dictionary=True)
        if parametros:
            cursor.execute(consulta, parametros)
        else:
            cursor.execute(consulta)
            
        if consulta.strip().upper().startswith("SELECT"):
            return cursor.fetchall()
        else:
            conexion.commit()
            return cursor.lastrowid if return_id else cursor.rowcount

    except Error as error:
        conexion.rollback()
        print(f"Error al ejecutar la transacción SQL: {error}")
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conexion.is_connected():
            conexion.close()


def ejecutar_transaccion(operacion):
    conexion = obtener_conexion()
    if not conexion:
        raise RuntimeError("No se pudo establecer conexión con la base de datos.")

    cursor = None
    try:
        cursor = conexion.cursor(dictionary=True)
        resultado = operacion(cursor)
        conexion.commit()
        return resultado
    except Exception:
        conexion.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conexion.is_connected():
            conexion.close()
