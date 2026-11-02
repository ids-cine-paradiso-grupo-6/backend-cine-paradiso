import mysql.connector
from src.constants import DB_CONFIG
import bcrypt

def crear_cliente_service(data):
    email = data.get("email")
    password = data.get("clave")
    nombre = data.get("nombre_completo")

    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("SELECT id FROM usuarios WHERE email = %s", (email,))
        cliente_existente = cursor.fetchone()
        if cliente_existente:
            return {"error": "El correo ya está registrado."}, 409

        
        hashed_clave = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        query = "INSERT INTO usuarios (nombre_completo, email, clave) VALUES (%s, %s, %s)"
        cursor.execute(query, (nombre, email, hashed_clave))
        conexion.commit() # Guarda los cambios en MySQL

        nuevo_id = cursor.lastrowid

        return {
            "message": "Cliente registrado exitosamente",
            "cliente": {
                "id": nuevo_id,
                "nombre": nombre,
                "email": email
            }
        }, 201

    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500

    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()