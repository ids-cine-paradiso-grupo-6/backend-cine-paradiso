import mysql.connector
import bcrypt
from src.constants import DB_CONFIG


def _es_administrador(cursor, auth_header):
    token = auth_header.split(" ", 1)[1]
    cursor.execute("SELECT rol FROM usuarios WHERE token_sesion = %s", (token,))
    usuario = cursor.fetchone()
    return bool(usuario and usuario["rol"] == "admin")


def obtener_usuario_por_token_sesion(auth_header):
    token = auth_header.split(' ')[1]
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, nombre_completo, email, rol FROM usuarios WHERE token_sesion = %s", (token,))
        usuario = cursor.fetchone()
        if not usuario:
            return {"error": "Token invalido o sesion expirada"}, 401

        return {
            "id": usuario["id"],
            "nombre_completo": usuario["nombre_completo"],
            "email": usuario["email"],
            "rol": usuario["rol"]
        }, 200
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

def modificar_perfil_service(auth_header, datos):
    token = auth_header.split(' ')[1]
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT id, nombre_completo FROM usuarios WHERE token_sesion = %s", (token,))
        usuario = cursor.fetchone()
        if not usuario:
            return {"error": "Token invalido o sesion expirada"}, 401
        
        cambios = []
        valores = []
        for campo in ("nombre_completo", "clave"):
            if campo in datos:
                valor = datos[campo]
                if campo == "clave":
                    valor = bcrypt.hashpw(valor.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                cambios.append(f"{campo} = %s")
                valores.append(valor)

        cursor.execute(
            f"UPDATE usuarios SET {', '.join(cambios)} WHERE id = %s",
            (*valores, usuario["id"]),
        )
        conexion.commit()
        return {
            "id": usuario["id"],
            "nombre_completo": datos.get("nombre_completo", usuario["nombre_completo"]),
        }, 200
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

def listar_usuarios_service(auth_header):
    token = auth_header.split(" ")[1]
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT rol FROM usuarios WHERE token_sesion = %s", (token,))
        resultado = cursor.fetchone()
        if not resultado or resultado['rol'] != 'admin':
            return {"error": "Acceso denegado: Se requiere rol de administrador"}, 403
        
        cursor.execute("SELECT id, nombre_completo, email, rol, cuenta_confirmada FROM usuarios")
        usuarios = cursor.fetchall()
        return usuarios, 200
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()


def crear_usuario_admin_service(auth_header, datos):
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)
        if not _es_administrador(cursor, auth_header):
            return {"error": "Acceso denegado: Se requiere rol de administrador."}, 403

        cursor.execute("SELECT id FROM usuarios WHERE email = %s", (datos["email"],))
        if cursor.fetchone():
            return {"error": "El correo ya está registrado."}, 409

        hashed_clave = bcrypt.hashpw(datos["clave"].encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cursor.execute(
            "INSERT INTO usuarios (nombre_completo, email, clave, rol, cuenta_confirmada) "
            "VALUES (%s, %s, %s, %s, TRUE)",
            (datos["nombre_completo"], datos["email"], hashed_clave, datos["rol"]),
        )
        conexion.commit()

        return {
            "mensaje": "Usuario creado correctamente.",
            "id": cursor.lastrowid,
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


def obtener_usuario_id_service(auth_header, id):
    token = auth_header.split(" ")[1]
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT rol FROM usuarios WHERE token_sesion = %s", (token,))
        resultado = cursor.fetchone()
        if not resultado or resultado['rol'] != 'admin':
            return {"error": "Acceso denegado: Se requiere rol de administrador"}, 403
        
        cursor.execute("SELECT id, nombre_completo, email, rol, cuenta_confirmada FROM usuarios WHERE id = %s", (id,))
        usuario = cursor.fetchone()
        if not usuario:
            return {"error": "Usuario no encontrado"}, 404
        return usuario, 200
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

def modificar_usuario_admin_service(id, auth_header, datos):
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)

        if not _es_administrador(cursor, auth_header):
            return{"error": "Acceso denegado: Se requiere rol de administrador."}, 403

        cursor.execute("SELECT id FROM usuarios WHERE id = %s", (id,))
        if not cursor.fetchone():
            return {"error": "Usuario no encontrado"}, 404

        if "email" in datos:
            cursor.execute("SELECT id FROM usuarios WHERE email = %s AND id != %s", (datos["email"], id))
            if cursor.fetchone():
                return {"error": "El correo ya está registrado."}, 409

        cambios = []
        valores = []
        for campo in ("nombre_completo", "email", "rol", "clave"):
            if campo in datos:
                valor = datos[campo]
                if campo == "clave":
                    valor = bcrypt.hashpw(valor.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                cambios.append(f"{campo} = %s")
                valores.append(valor)

        cursor.execute(
            f"UPDATE usuarios SET {', '.join(cambios)} WHERE id = %s",
            (*valores, id),
        )
        conexion.commit()

        return {
            "mensaje": "Usuario actualizado correctamente.",
            "id": id,
            **{campo: valor for campo, valor in datos.items() if campo != "clave"},
        }, 200
    
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

def eliminar_usuario_id_service(id, auth_header):
    token = auth_header.split(" ")[1]
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor(dictionary=True)
    
        cursor.execute("SELECT rol FROM usuarios WHERE token_sesion = %s", (token,))
        resultado = cursor.fetchone()
    
        if not resultado or resultado['rol'] != 'admin':
            return{"error": "Acceso denegado: Se requiere rol de administrador."}, 403
            
        cursor.execute("DELETE FROM usuarios WHERE id = %s", (id,))
        conexion.commit()
        if cursor.rowcount == 0:
            return {"error": "No se encontró un usuario con ese ID."}, 404
        return {
                "mensaje": f"Usuario con ID {id} eliminado correctamente"
            }, 200
            
    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        return {"error": f"Error en la base de datos: {err}"}, 500
    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()
