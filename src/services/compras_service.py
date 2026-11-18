from datetime import datetime, timedelta

from src.constants import HORAS_MINIMAS_CANCELACION
from db.db import ejecutar_consulta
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
    return valor


def obtener_funcion(id_funcion):
    return _uno(
        """SELECT f.id, f.sala_id, f.precio, f.fecha_hora, f.idioma,
                  p.duracion_min, p.titulo
           FROM funciones f
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           WHERE f.id = %s""",
        (id_funcion,),
    )


def obtener_butaca(id_butaca):
    return _uno(
        "SELECT id, sala_id FROM butacas WHERE id = %s",
        (id_butaca,),
    )


def butaca_ocupada(id_funcion, id_butaca):
    fila = _uno(
        """SELECT id FROM entradas
           WHERE funcion_id = %s AND butaca_id = %s
             AND estado IN ('reservada', 'pagada', 'usada')""",
        (id_funcion, id_butaca),
    )
    return fila is not None


def obtener_servicio(id_servicio):
    return _uno(
        "SELECT id, precio, disponible FROM servicios WHERE id = %s",
        (id_servicio,),
    )


def obtener_compra(id_compra):
    compra = _uno(
        """SELECT id, usuario_id AS id_usuario, fecha_reserva AS fecha,
                  total, estado
           FROM reservas WHERE id = %s""",
        (id_compra,),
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

    compra["entradas"] = entradas or []
    compra["servicios"] = servicios or []
    return compra


def crear_compra(id_usuario, id_funcion, butacas, servicios):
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

    id_compra = _ejecutar(
        "INSERT INTO reservas (usuario_id, funcion_id, total, estado) VALUES (%s, %s, %s, 'confirmada')",
        (id_usuario, id_funcion, total),
    )

    for id_butaca in butacas:
        butaca = obtener_butaca(id_butaca)
        if butaca is None:
            raise LookupError(f"La butaca {id_butaca} no existe")
        if butaca["sala_id"] != funcion["sala_id"]:
            raise ValueError(f"La butaca {id_butaca} no pertenece a la sala de la función")
        if butaca_ocupada(id_funcion, id_butaca):
            raise ValueError(f"La butaca {id_butaca} ya está ocupada")

        id_entrada = _ejecutar(
            """INSERT INTO entradas
               (reserva_id, funcion_id, butaca_id, estado, qr_codigo)
               VALUES (%s, %s, %s, 'pagada', %s)""",
            (id_compra, id_funcion, id_butaca, ""),
        )

        codigo_qr = generar_qr(id_compra, id_entrada)
        _ejecutar(
            "UPDATE entradas SET qr_codigo = %s WHERE id = %s",
            (codigo_qr, id_entrada),
        )

    for s in servicios_validos:
        _ejecutar(
            """INSERT INTO reserva_servicios
               (reserva_id, servicio_id, cantidad, subtotal)
               VALUES (%s, %s, %s, %s)""",
            (id_compra, s["id_servicio"], s["cantidad"], s["subtotal"]),
        )

    return obtener_compra(id_compra)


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
             AND f.fecha_hora > NOW()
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
    limite = inicio - timedelta(hours=HORAS_MINIMAS_CANCELACION)
    if datetime.now() > limite:
        raise ValueError(
            f"Solo se puede cancelar hasta {HORAS_MINIMAS_CANCELACION} horas antes de la función"
        )

    _ejecutar("UPDATE reservas SET estado = 'cancelada' WHERE id = %s", (id_compra,))
    _ejecutar("UPDATE entradas SET estado = 'cancelada' WHERE reserva_id = %s", (id_compra,))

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
    if entrada["estado"] == "cancelada":
        raise ValueError("La entrada fue cancelada")
    if entrada["estado"] == "usada" or entrada["fecha_uso"] is not None:
        raise ValueError("La entrada ya fue utilizada")

    inicio = _a_datetime(entrada["fecha_hora"])
    fin = inicio + timedelta(minutes=int(entrada["duracion_min"]))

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