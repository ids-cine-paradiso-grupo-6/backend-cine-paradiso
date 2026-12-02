from datetime import datetime, timedelta

from src.constants import HORAS_MINIMAS_CANCELACION
from db.db import ejecutar_consulta, obtener_conexion
from src.utils import generar_qr


def _uno(sql, params=None):
    filas = ejecutar_consulta(sql, params)
    if not filas:
        return None
    return filas[0]


def _todos(sql, params=None):
    filas = ejecutar_consulta(sql, params)
    return filas or []


def _ejecutar(sql, params=None):
    return ejecutar_consulta(sql, params, return_id=True)


def _a_datetime(valor):
    if isinstance(valor, datetime):
        return valor
    if isinstance(valor, str):
        try:
            return datetime.strptime(valor, "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            return valor
    return valor


def _obtener_datos_usuario(id_usuario):
    return _uno(
        "SELECT id, email, nombre_completo FROM usuarios WHERE id = %s",
        (id_usuario,),
    )


def obtener_funcion(id_funcion):
    return _uno(
        """SELECT f.id, f.sala_id, f.precio, f.fecha_hora, f.idioma,
                  p.duracion_min, p.titulo
           FROM funciones f
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           WHERE f.id = %s""",
        (id_funcion,),
    )


def _obtener_datos_funcion_compra(id_funcion):
    """Trae datos extendidos de la función para el mail: película, fecha/hora,
    sala y local."""
    return _uno(
        """SELECT f.id AS id_funcion,
                  f.fecha_hora,
                  f.precio,
                  f.idioma,
                  p.titulo AS titulo_pelicula,
                  p.duracion_min,
                  s.nombre AS nombre_sala,
                  l.nombre AS nombre_local,
                  l.direccion AS direccion_local
           FROM funciones f
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           INNER JOIN salas s ON s.id = f.sala_id
           INNER JOIN locales l ON l.id = s.local_id
           WHERE f.id = %s""",
        (id_funcion,),
    )


def obtener_butaca(id_butaca):
    return _uno(
        "SELECT id, sala_id FROM butacas WHERE id = %s",
        (id_butaca,),
    )


def obtener_servicio(id_servicio):
    return _uno(
        "SELECT id, precio, disponible FROM servicios WHERE id = %s",
        (id_servicio,),
    )


def obtener_compra(id_compra):
    compra = _uno(
        """SELECT r.id, r.usuario_id AS id_usuario, r.funcion_id,
                  r.fecha_reserva AS fecha, r.total, r.estado,
                  COALESCE(
                      (SELECT TIMESTAMPDIFF(MINUTE, DATE_SUB(NOW(), INTERVAL 3 HOUR), f.fecha_hora) > %s
                       FROM entradas e
                       INNER JOIN funciones f ON f.id = e.funcion_id
                       WHERE e.reserva_id = r.id
                       LIMIT 1),
                      (SELECT TIMESTAMPDIFF(MINUTE, DATE_SUB(NOW(), INTERVAL 3 HOUR), f.fecha_hora) > %s
                       FROM funciones f
                       WHERE f.id = r.funcion_id),
                      0
                  ) AS puede_cancelar
           FROM reservas r
           WHERE r.id = %s""",
        (HORAS_MINIMAS_CANCELACION * 60, HORAS_MINIMAS_CANCELACION * 60, id_compra),
    )
    if compra is None:
        return None
    entradas = _todos(
        """SELECT e.id, e.butaca_id AS id_butaca, e.estado, e.qr_codigo,
                  b.fila, b.numero
           FROM entradas e
           INNER JOIN butacas b ON b.id = e.butaca_id
           WHERE e.reserva_id = %s""",
        (id_compra,),
    )

    servicios = _todos(
        """SELECT rs.servicio_id AS id_servicio, s.nombre,
                  rs.cantidad, rs.subtotal
           FROM reserva_servicios rs
           INNER JOIN servicios s ON s.id = rs.servicio_id
           WHERE rs.reserva_id = %s""",
        (id_compra,),
    )

    datos_funcion = _obtener_datos_funcion_compra(compra["funcion_id"]) if compra.get("funcion_id") else None

    compra["entradas"] = entradas or []
    compra["servicios"] = servicios or []
    compra["funcion"] = datos_funcion or {}
    return compra


def crear_compra(id_usuario, id_funcion, butacas, servicios):
    """Crea una compra completa de forma ATÓMICA.

    Maneja elegantemente el caso en que el usuario ya tenga una reserva 'pendiente'
    (bloqueo temporal) para esta función: la recicla en lugar de fallar por 
    "butaca ocupada" contra uno mismo.
    """
    from mysql.connector import Error
    from src.services.funciones_service import liberar_bloqueos_expirados

    funcion = obtener_funcion(id_funcion)
    if funcion is None:
        raise LookupError("La función no existe")

    total_entradas = float(funcion["precio"]) * len(butacas)

    total_servicios = 0.0
    servicios_validos = []
    for s in servicios:
        servicio = obtener_servicio(s["id_servicio"])
        if servicio is None:
            raise LookupError(f"El servicio {s['id_servicio']} no existe")
        if not servicio["disponible"]:
            raise ValueError(f"El servicio {s['id_servicio']} no está disponible")
        subtotal = float(servicio["precio"]) * s["cantidad"]
        total_servicios += subtotal
        servicios_validos.append({
            "id_servicio": servicio["id"],
            "cantidad": s["cantidad"],
            "subtotal": subtotal,
        })

    total = total_entradas + total_servicios

    conexion = obtener_conexion()
    if not conexion:
        raise Error("No se pudo conectar con la base de datos")

    cursor = None
    try:
        cursor = conexion.cursor(dictionary=True)

        # 0) Limpiar bloqueos vencidos (de cualquier usuario) para esta función,
        #    así no frenan la compra butacas que ya deberían estar libres.
        liberar_bloqueos_expirados(cursor, id_funcion)

        # 1) Buscar reservas PENDIENTES de este usuario para esta función
        cursor.execute(
            "SELECT id FROM reservas WHERE usuario_id = %s AND funcion_id = %s AND estado = 'pendiente' ORDER BY id",
            (id_usuario, id_funcion)
        )
        reservas_pendientes = cursor.fetchall()

        if reservas_pendientes:
            id_compra = reservas_pendientes[0]["id"]

            # Si por algún motivo quedó más de una pendiente del mismo usuario,
            # se reciclan: se conserva la primera y se borran las demás.
            for extra in reservas_pendientes[1:]:
                cursor.execute("DELETE FROM entradas WHERE reserva_id = %s", (extra["id"],))
                cursor.execute("DELETE FROM reserva_servicios WHERE reserva_id = %s", (extra["id"],))
                cursor.execute("DELETE FROM reservas WHERE id = %s", (extra["id"],))
            
            # Limpiamos las entradas y servicios anteriores de esta reserva pendiente 
            # para evitar inconsistencias (ej: el usuario bloqueó 3 butacas pero ahora paga 2)
            cursor.execute("DELETE FROM entradas WHERE reserva_id = %s", (id_compra,))
            cursor.execute("DELETE FROM reserva_servicios WHERE reserva_id = %s", (id_compra,))
            
            # Actualizamos la reserva pendiente a confirmada y ajustamos el total
            # (expira_en se limpia: ya no es un bloqueo temporal)
            cursor.execute(
                "UPDATE reservas SET estado = 'confirmada', total = %s, expira_en = NULL WHERE id = %s",
                (total, id_compra)
            )
        else:
            # Insertar la reserva nueva desde cero
            cursor.execute(
                "INSERT INTO reservas (usuario_id, funcion_id, total, estado) VALUES (%s, %s, %s, 'confirmada')",
                (id_usuario, id_funcion, total),
            )
            id_compra = cursor.lastrowid

        # 2) Validar butacas e insertar entradas
        for id_butaca in butacas:
            cursor.execute(
                "SELECT id, sala_id FROM butacas WHERE id = %s",
                (id_butaca,),
            )
            butaca = cursor.fetchone()
            if butaca is None:
                raise LookupError(f"La butaca {id_butaca} no existe")
            if butaca["sala_id"] != funcion["sala_id"]:
                raise ValueError(f"La butaca {id_butaca} no pertenece a la sala de la función")

            # Chequeo: ¿Ya existe una entrada para esta butaca y función?
            cursor.execute(
                """SELECT e.id, r.usuario_id, r.estado as reserva_estado 
                   FROM entradas e
                   JOIN reservas r ON e.reserva_id = r.id
                   WHERE e.funcion_id = %s AND e.butaca_id = %s""",
                (id_funcion, id_butaca),
            )
            entrada_existente = cursor.fetchone()

            if entrada_existente:
                # Si la entrada existe, pero es parte de una reserva PENDIENTE del MISMO usuario,
                # la ignoramos porque ya la borramos arriba (o la estamos por reciclar).
                # Si es de otro usuario o ya está confirmada/pagada, sí está ocupada.
                es_mismo_usuario_pendiente = (
                    entrada_existente['usuario_id'] == id_usuario and 
                    entrada_existente['reserva_estado'] == 'pendiente'
                )
                if not es_mismo_usuario_pendiente:
                    raise ValueError(f"La butaca {id_butaca} ya está ocupada")

            # Entrada nueva (o reciclada, ya que borramos las anteriores si era pendiente)
            cursor.execute(
                """INSERT INTO entradas
                   (reserva_id, funcion_id, butaca_id, estado, qr_codigo)
                   VALUES (%s, %s, %s, 'pagada', %s)""",
                (id_compra, id_funcion, id_butaca, ""),
            )
            id_entrada = cursor.lastrowid

            # Generar y asignar QR
            codigo_qr = generar_qr(id_compra, id_entrada)
            cursor.execute(
                "UPDATE entradas SET qr_codigo = %s WHERE id = %s",
                (codigo_qr, id_entrada),
            )

        # 3) Insertar servicios
        for s in servicios_validos:
            cursor.execute(
                """INSERT INTO reserva_servicios
                   (reserva_id, servicio_id, cantidad, subtotal)
                   VALUES (%s, %s, %s, %s)""",
                (id_compra, s["id_servicio"], s["cantidad"], s["subtotal"]),
            )

        # 4) Commit único
        conexion.commit()

    except Exception:
        if conexion:
            conexion.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()
        if conexion.is_connected():
            conexion.close()

    # Releer la compra ya confirmada
    compra = obtener_compra(id_compra)

    # Enviar mail fuera de la transacción: si falla el SMTP, la compra ya está OK.
    _enviar_mail_compra(id_usuario, compra)

    return compra


def _enviar_mail_compra(id_usuario, compra):
    if not compra:
        return
    try:
        from src.services.email_service import enviar_ticket_compra

        usuario = _obtener_datos_usuario(id_usuario)
        if not usuario or not usuario.get("email"):
            return

        url_ver_compra = f"http://127.0.0.1:8080/mis-compras/{compra['id']}"

        enviar_ticket_compra(
            email_destino=usuario["email"],
            nombre_usuario=usuario.get("nombre_completo") or "cliente",
            compra=compra,
            url_ver_compra=url_ver_compra,
        )
    except Exception as e:
        print(f"No se pudo enviar el mail de la compra {compra.get('id')}: {e}")


def listar_compras(id_usuario, limit, offset):
    filas = _todos(
        """SELECT id, fecha_reserva AS fecha, total, estado
           FROM reservas
           WHERE usuario_id = %s
           ORDER BY fecha_reserva DESC LIMIT %s OFFSET %s""",
        (id_usuario, limit, offset),
    )
    total = _uno(
        "SELECT COUNT(*) AS total FROM reservas WHERE usuario_id = %s",
        (id_usuario,),
    )
    return filas or [], total["total"]


def listar_entradas_activas(id_usuario):
    return _todos(
        """SELECT r.id AS id_compra, e.id AS id_entrada, e.qr_codigo,
                  b.fila, b.numero, f.fecha_hora,
                  p.titulo AS pelicula, p.poster_url,
                  s.nombre AS sala, l.nombre AS sucursal
           FROM reservas r
           INNER JOIN entradas e ON e.reserva_id = r.id
           INNER JOIN butacas b ON b.id = e.butaca_id
           INNER JOIN funciones f ON f.id = e.funcion_id
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           INNER JOIN salas s ON s.id = f.sala_id
           INNER JOIN locales l ON l.id = s.local_id
           WHERE r.usuario_id = %s
             AND r.estado = 'confirmada'
             AND e.estado = 'pagada'
             AND e.fecha_uso IS NULL
             AND DATE_ADD(f.fecha_hora, INTERVAL COALESCE(p.duracion_min, 0) MINUTE) > DATE_SUB(NOW(), INTERVAL 3 HOUR)
           ORDER BY f.fecha_hora, r.id, e.id""",
        (id_usuario,),
    )


def listar_peliculas_vistas(id_usuario):
    return _todos(
        """SELECT p.id AS id_pelicula, p.titulo, p.poster_url,
                  GROUP_CONCAT(DISTINCT g.nombre ORDER BY g.nombre SEPARATOR ', ') AS generos,
                  MAX(e.fecha_uso) AS fecha_vista
           FROM reservas r
           INNER JOIN entradas e ON e.reserva_id = r.id
           INNER JOIN funciones f ON f.id = e.funcion_id
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           LEFT JOIN pelicula_genero pg ON pg.pelicula_id = p.id
           LEFT JOIN generos g ON g.id = pg.genero_id
           WHERE r.usuario_id = %s
             AND r.estado = 'confirmada'
             AND e.estado = 'usada'
             AND e.fecha_uso IS NOT NULL
             AND f.fecha_hora < NOW()
           GROUP BY p.id, p.titulo, p.poster_url
           ORDER BY fecha_vista DESC""",
        (id_usuario,),
    )


def cancelar_compra(id_compra, id_usuario):
    """Cancela la reserva y BORRA las entradas asociadas."""
    compra = _uno(
        "SELECT id, usuario_id AS id_usuario, estado FROM reservas WHERE id = %s",
        (id_compra,),
    )
    if compra is None:
        raise LookupError("La compra no existe")
    if compra["id_usuario"] != id_usuario:
        raise PermissionError("La compra no pertenece al usuario")
    if compra["estado"] == "cancelada":
        raise ValueError("La compra ya está cancelada")

    primera_entrada = _uno(
        """SELECT f.fecha_hora
           FROM entradas e
           INNER JOIN funciones f ON f.id = e.funcion_id
           WHERE e.reserva_id = %s LIMIT 1""",
        (id_compra,),
    )
    if primera_entrada is None:
        raise LookupError("La compra no tiene entradas asociadas")

    inicio = _a_datetime(primera_entrada["fecha_hora"])
    if not isinstance(inicio, datetime):
        raise ValueError("La función tiene una fecha inválida")

    limite = inicio - timedelta(hours=HORAS_MINIMAS_CANCELACION)
    if datetime.now() > limite:
        raise ValueError(
            f"Solo se puede cancelar hasta {HORAS_MINIMAS_CANCELACION} horas antes de la función"
        )

    _ejecutar("DELETE FROM entradas WHERE reserva_id = %s", (id_compra,))
    _ejecutar("UPDATE reservas SET estado = 'cancelada' WHERE id = %s", (id_compra,))

    return obtener_compra(id_compra)


def validar_codigo_qr(codigo_qr):
    entrada = _uno(
        """SELECT e.id, e.reserva_id, e.estado, e.fecha_uso,
                  f.fecha_hora, p.duracion_min
           FROM entradas e
           INNER JOIN funciones f ON f.id = e.funcion_id
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           WHERE e.qr_codigo = %s""",
        (codigo_qr,),
    )
    if entrada is None:
        raise LookupError("El código QR no corresponde a ninguna entrada")

    if not isinstance(entrada, dict):
        raise ValueError(
            f"Respuesta inesperada de la base de datos: {type(entrada).__name__}"
        )

    if entrada["estado"] == "cancelada":
        raise ValueError("La entrada fue cancelada")
    if entrada["estado"] == "usada" or entrada["fecha_uso"] is not None:
        raise ValueError("La entrada ya fue utilizada")

    fecha_hora = entrada["fecha_hora"]
    if isinstance(fecha_hora, str):
        try:
            fecha_hora = datetime.strptime(fecha_hora, "%Y-%m-%d %H:%M:%S")
        except (ValueError, TypeError):
            raise ValueError("La función tiene una fecha inválida")
    if not isinstance(fecha_hora, datetime):
        raise ValueError("La función tiene una fecha inválida")

    duracion = entrada["duracion_min"]
    if duracion is None:
        raise ValueError("La película no tiene duración cargada")

    inicio = fecha_hora
    fin = inicio + timedelta(minutes=int(duracion))

    hoy = datetime.now().date()
    if inicio.date() != hoy:
        raise ValueError("La entrada no corresponde a la fecha de hoy")

    ahora = datetime.now()
    margen = timedelta(minutes=30)
    if not (inicio - margen <= ahora <= fin):
        raise ValueError("No es el horario de la función")

    _ejecutar(
        "UPDATE entradas SET estado = 'usada', fecha_uso = NOW() WHERE id = %s",
        (entrada["id"],),
    )

    return {
        "id_entrada": entrada["id"],
        "id_compra": entrada["reserva_id"],
        "estado": "usada",
    }


def obtener_usuario_por_token(token):
    """Devuelve el usuario dueño del token_sesion, o None si no existe."""
    if not token:
        return None
    return _uno(
        """SELECT id, email, rol
           FROM usuarios
           WHERE token_sesion = %s""",
        (token,),
    )