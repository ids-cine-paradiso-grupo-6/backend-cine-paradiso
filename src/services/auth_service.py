import mysql.connector
from src.constants import DB_CONFIG
import bcrypt
import secrets

from src.services.email_service import (
    enviar_confirmacion_cuenta,
    enviar_recuperacion_clave,
)

# URL base del frontend (para los links en los mails)
FRONTEND_URL = "http://127.0.0.1:8080"


def crear_cliente_service(data):
    email = data.get("email")
    password = data.get("clave")
    nombre = data.get("nombre_completo")

    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if not conexion:
            return {"error": "No se pudo establecer conexión con la base de datos."}, 500

        cursor = conexion.cursor(dictionary=True)

        cursor.execute("SELECT id FROM usuarios WHERE email = %s", (email,))
        cliente_existente = cursor.fetchone()
        if cliente_existente:
            return {"error": "El correo ya está registrado."}, 409

        hashed_clave = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Cada cuenta nueva recibe un token único de confirmación.
        token_verificacion = secrets.token_urlsafe(32)

        query = """
            INSERT INTO usuarios
                (nombre_completo, email, clave, token_verificacion, cuenta_confirmada)
            VALUES (%s, %s, %s, %s, FALSE)
        """
        cursor.execute(
            query,
            (nombre, email, hashed_clave, token_verificacion)
        )
        conexion.commit()

        nuevo_id = cursor.lastrowid

        # Enviar el correo de confirmación.
        # Si falla el envío, el registro queda creado pero sin confirmar.
        try:
            url_confirmacion = (
                f"{FRONTEND_URL}/confirmar/{token_verificacion}"
            )

            enviado = enviar_confirmacion_cuenta(
                email_destino=email,
                nombre_usuario=nombre,
                url_login=url_confirmacion,
            )

            if not enviado:
                print(
                    f"No se pudo enviar el mail de confirmación a {email}."
                )

        except Exception as e:
            print(
                f"No se pudo enviar el mail de confirmación a {email}: {e}"
            )

        return {
            "message": (
                "Usuario registrado exitosamente. "
                "Revisa tu correo para confirmar la cuenta."
            ),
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


def confirmar_cuenta_service(token):
    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if not conexion:
            return {"error": "No se pudo establecer conexión con la base de datos."}, 500

        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, cuenta_confirmada
            FROM usuarios
            WHERE token_verificacion = %s
            """,
            (token,)
        )
        usuario = cursor.fetchone()

        if not usuario:
            return {
                "error": "Token de verificación inválido o expirado."
            }, 400

        if usuario.get("cuenta_confirmada") == 1:
            return {
                "message": "La cuenta ya se encontraba confirmada anteriormente."
            }, 200

        query = """
            UPDATE usuarios
            SET cuenta_confirmada = TRUE,
                token_verificacion = NULL
            WHERE id = %s
        """
        cursor.execute(query, (usuario["id"],))
        conexion.commit()

        return {
            "message": "Cuenta confirmada exitosamente."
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


def login_usuario_service(data):
    email = data.get("email")
    password = data.get("clave")

    if not email or not password:
        return {
            "error": "El correo y la contraseña son obligatorios."
        }, 400

    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if not conexion:
            return {
                "error": "No se pudo establecer conexión con la base de datos."
            }, 500

        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, nombre_completo, email, clave, cuenta_confirmada
            FROM usuarios
            WHERE email = %s
            """,
            (email,)
        )
        usuario = cursor.fetchone()

        if not usuario:
            return {"error": "Email inválido."}, 401

        password_valida = bcrypt.checkpw(
            password.encode("utf-8"),
            usuario["clave"].encode("utf-8")
        )

        if not password_valida:
            return {"error": "Clave inválida."}, 401

        if not usuario["cuenta_confirmada"]:
            return {
                "error": (
                    "La cuenta no está confirmada. "
                    "Por favor, verifica tu correo antes de iniciar sesión."
                )
            }, 403

        token_sesion = secrets.token_hex(32)

        cursor.execute(
            "UPDATE usuarios SET token_sesion = %s WHERE id = %s",
            (token_sesion, usuario["id"])
        )
        conexion.commit()

        return {
            "message": "¡Inicio de sesión exitoso!",
            "usuario": {
                "id": usuario["id"],
                "nombre": usuario["nombre_completo"],
                "email": usuario["email"],
                "token_sesion": token_sesion
            }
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


def recuperar_clave_service(data):
    email = data.get("email")
    if not email:
        return {"error": "El campo email es obligatorio."}, 400

    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if not conexion:
            return {"error": "Error de conexión con la base de datos."}, 500

        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, nombre_completo FROM usuarios WHERE email = %s",
            (email,)
        )
        usuario = cursor.fetchone()

        if usuario:
            token_recuperacion = secrets.token_urlsafe(32)

            cursor.execute(
                "UPDATE usuarios SET token_verificacion = %s WHERE id = %s",
                (token_recuperacion, usuario["id"])
            )
            conexion.commit()

            try:
                url_reset = (
                    f"{FRONTEND_URL}/restablecer/{token_recuperacion}"
                )

                enviado = enviar_recuperacion_clave(
                    email_destino=email,
                    nombre_usuario=usuario.get("nombre_completo") or "cliente",
                    url_login=url_reset,
                )

                if not enviado:
                    print(
                        f"No se pudo enviar el mail de recuperación a {email}."
                    )

            except Exception as e:
                print(
                    f"No se pudo enviar el mail de recuperación a {email}: {e}"
                )

        return {
            "message": (
                "Si el correo está registrado, recibirás un enlace "
                "para restablecer tu contraseña."
            )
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


def restablecer_clave_service(data):
    token = data.get("token")
    nueva_clave = data.get("nueva_clave")

    if not token or not nueva_clave:
        return {
            "error": "El token y la nueva clave son obligatorios."
        }, 400

    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        if not conexion:
            return {"error": "Error de conexión con la base de datos."}, 500

        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            "SELECT id FROM usuarios WHERE token_verificacion = %s",
            (token,)
        )
        usuario = cursor.fetchone()

        if not usuario:
            return {"error": "Token inválido o expirado."}, 400

        hashed_clave = bcrypt.hashpw(
            nueva_clave.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        cursor.execute(
            """
            UPDATE usuarios
            SET clave = %s,
                token_verificacion = NULL
            WHERE id = %s
            """,
            (hashed_clave, usuario["id"])
        )
        conexion.commit()

        return {
            "message": (
                "¡Contraseña restablecida exitosamente! "
                "Ya puedes iniciar sesión con tu nueva clave."
            )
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


def cerrar_sesion_usuario(auth_header):
    token = auth_header.split(" ")[1]

    conexion = None
    cursor = None
    try:
        conexion = mysql.connector.connect(**DB_CONFIG)
        cursor = conexion.cursor()

        cursor.execute(
            """
            UPDATE usuarios
            SET token_sesion = NULL
            WHERE token_sesion = %s
            """,
            (token,)
        )
        conexion.commit()

        if cursor.rowcount == 0:
            return {
                "error": "Token no encontrado o sesion ya cerrada"
            }, 404

        return {
            "mensaje": "Sesion cerrada con exito",
            "token_sesion": token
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