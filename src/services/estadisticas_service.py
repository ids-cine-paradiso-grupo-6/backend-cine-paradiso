from datetime import datetime, timedelta

from db.db import ejecutar_consulta


def _uno(sql, params=None):
    filas = ejecutar_consulta(sql, params)
    if not filas:
        return None
    return filas[0]


def _todos(sql, params=None):
    filas = ejecutar_consulta(sql, params)
    return filas or []


def _rango_ultimos_30_dias():
    hasta = datetime.now()
    desde = hasta - timedelta(days=30)
    return desde, hasta


def _a_float(valor):
    if valor is None:
        return 0.0
    return float(valor)


def _a_int(valor):
    if valor is None:
        return 0
    return int(valor)


def ocupacion_por_funcion(desde, hasta):
    return _todos(
        """SELECT f.id AS funcion_id,
                  p.titulo AS pelicula,
                  s.nombre AS sala,
                  f.fecha_hora,
                  COUNT(b.id) AS butacas_totales,
                  SUM(CASE WHEN r.estado = 'confirmada' THEN 1 ELSE 0 END) AS butacas_vendidas,
                  ROUND(
                    SUM(CASE WHEN r.estado = 'confirmada' THEN 1 ELSE 0 END)
                    * 100.0 / NULLIF(COUNT(b.id), 0), 2
                  ) AS ocupacion_pct
           FROM funciones f
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           INNER JOIN salas s ON s.id = f.sala_id
           LEFT JOIN butacas b ON b.sala_id = f.sala_id
           LEFT JOIN entradas e ON e.funcion_id = f.id
                                AND e.butaca_id = b.id
           LEFT JOIN reservas r ON r.id = e.reserva_id
                                AND r.estado = 'confirmada'
           WHERE f.fecha_hora BETWEEN %s AND %s
           GROUP BY f.id, p.titulo, s.nombre, f.fecha_hora
           ORDER BY f.fecha_hora DESC""",
        (desde, hasta),
    )


def ocupacion_por_pelicula(desde, hasta):
    return _todos(
        """SELECT p.id AS pelicula_id,
                  p.titulo AS pelicula,
                  COUNT(DISTINCT f.id) AS funciones,
                  SUM(CASE WHEN r.estado = 'confirmada' THEN 1 ELSE 0 END) AS entradas_vendidas,
                  COUNT(DISTINCT b.id) AS butacas_ofertadas,
                  ROUND(
                    SUM(CASE WHEN r.estado = 'confirmada' THEN 1 ELSE 0 END)
                    * 100.0 / NULLIF(COUNT(DISTINCT CONCAT(f.id, '-', b.id)), 0), 2
                  ) AS ocupacion_pct
           FROM funciones f
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           LEFT JOIN butacas b ON b.sala_id = f.sala_id
           LEFT JOIN entradas e ON e.funcion_id = f.id
                                AND e.butaca_id = b.id
           LEFT JOIN reservas r ON r.id = e.reserva_id
                                AND r.estado = 'confirmada'
           WHERE f.fecha_hora BETWEEN %s AND %s
           GROUP BY p.id, p.titulo
           ORDER BY entradas_vendidas DESC""",
        (desde, hasta),
    )


def ocupacion_promedio(desde, hasta):
    fila = _uno(
        """SELECT ROUND(
                    SUM(CASE WHEN r.estado = 'confirmada' THEN 1 ELSE 0 END)
                    * 100.0 / NULLIF(COUNT(DISTINCT CONCAT(f.id, '-', b.id)), 0), 2
                  ) AS ocupacion_promedio_pct
           FROM funciones f
           LEFT JOIN butacas b ON b.sala_id = f.sala_id
           LEFT JOIN entradas e ON e.funcion_id = f.id
                                AND e.butaca_id = b.id
           LEFT JOIN reservas r ON r.id = e.reserva_id
                                AND r.estado = 'confirmada'
           WHERE f.fecha_hora BETWEEN %s AND %s""",
        (desde, hasta),
    )
    return _a_float(fila["ocupacion_promedio_pct"]) if fila else 0.0


def ventas_por_genero(desde, hasta):
    return _todos(
        """SELECT g.nombre AS genero,
                  COUNT(e.id) AS entradas_vendidas,
                  SUM(f.precio) AS ventas_totales
           FROM entradas e
           INNER JOIN reservas r ON r.id = e.reserva_id
           INNER JOIN funciones f ON f.id = e.funcion_id
           INNER JOIN pelicula_genero pg ON pg.pelicula_id = f.pelicula_id
           INNER JOIN generos g ON g.id = pg.genero_id
           WHERE r.estado = 'confirmada'
             AND f.fecha_hora BETWEEN %s AND %s
           GROUP BY g.id, g.nombre
           ORDER BY ventas_totales DESC""",
        (desde, hasta),
    )


def ventas_por_dia(desde, hasta):
    return _todos(
        """SELECT DATE(f.fecha_hora) AS fecha,
                  COUNT(e.id) AS entradas_vendidas,
                  SUM(f.precio) AS ventas_totales
           FROM entradas e
           INNER JOIN reservas r ON r.id = e.reserva_id
           INNER JOIN funciones f ON f.id = e.funcion_id
           WHERE r.estado = 'confirmada'
             AND f.fecha_hora BETWEEN %s AND %s
           GROUP BY DATE(f.fecha_hora)
           ORDER BY fecha ASC""",
        (desde, hasta),
    )


def ventas_totales(desde, hasta):
    fila = _uno(
        """SELECT COUNT(e.id) AS entradas_vendidas,
                  COALESCE(SUM(f.precio), 0) AS ventas_totales
           FROM entradas e
           INNER JOIN reservas r ON r.id = e.reserva_id
           INNER JOIN funciones f ON f.id = e.funcion_id
           WHERE r.estado = 'confirmada'
             AND f.fecha_hora BETWEEN %s AND %s""",
        (desde, hasta),
    )
    if fila is None:
        return {"entradas_vendidas": 0, "ventas_totales": 0.0}
    return {
        "entradas_vendidas": _a_int(fila["entradas_vendidas"]),
        "ventas_totales": _a_float(fila["ventas_totales"]),
    }


def franjas_horarias(desde, hasta):
    return _todos(
        """SELECT CASE
                    WHEN HOUR(f.fecha_hora) < 12 THEN 'mañana'
                    WHEN HOUR(f.fecha_hora) < 18 THEN 'tarde'
                    ELSE 'noche'
                  END AS franja,
                  COUNT(e.id) AS entradas_vendidas,
                  SUM(f.precio) AS ventas_totales
           FROM entradas e
           INNER JOIN reservas r ON r.id = e.reserva_id
           INNER JOIN funciones f ON f.id = e.funcion_id
           WHERE r.estado = 'confirmada'
             AND f.fecha_hora BETWEEN %s AND %s
           GROUP BY franja
           ORDER BY FIELD(franja, 'mañana', 'tarde', 'noche')""",
        (desde, hasta),
    )


def cancelaciones(desde, hasta):
    fila = _uno(
        """SELECT COUNT(*) AS total_cancelaciones,
                  COALESCE(SUM(total), 0) AS monto_cancelado
           FROM reservas
           WHERE estado = 'cancelada'
             AND fecha_reserva BETWEEN %s AND %s""",
        (desde, hasta),
    )
    if fila is None:
        return {"total_cancelaciones": 0, "monto_cancelado": 0.0}
    return {
        "total_cancelaciones": _a_int(fila["total_cancelaciones"]),
        "monto_cancelado": _a_float(fila["monto_cancelado"]),
    }


def peliculas_mejor_rendimiento(desde, hasta):
    return _todos(
        """SELECT p.id AS pelicula_id,
                  p.titulo AS pelicula,
                  COUNT(e.id) AS entradas_vendidas,
                  SUM(f.precio) AS ventas_totales,
                  ROUND(
                    COUNT(e.id) * 100.0
                    / NULLIF(COUNT(DISTINCT CONCAT(f.id, '-', b.id)), 0), 2
                  ) AS ocupacion_pct
           FROM funciones f
           INNER JOIN peliculas p ON p.id = f.pelicula_id
           LEFT JOIN butacas b ON b.sala_id = f.sala_id
           LEFT JOIN entradas e ON e.funcion_id = f.id
                                AND e.butaca_id = b.id
           LEFT JOIN reservas r ON r.id = e.reserva_id
                                AND r.estado = 'confirmada'
           WHERE f.fecha_hora BETWEEN %s AND %s
             AND (e.id IS NULL OR r.estado = 'confirmada')
           GROUP BY p.id, p.titulo
           HAVING entradas_vendidas > 0
           ORDER BY ventas_totales DESC""",
        (desde, hasta),
    )


def obtener_estadisticas():
    desde, hasta = _rango_ultimos_30_dias()
    return {
        "rango": {
            "desde": desde.strftime("%Y-%m-%d %H:%M:%S"),
            "hasta": hasta.strftime("%Y-%m-%d %H:%M:%S"),
        },
        "resumen": ventas_totales(desde, hasta),
        "ocupacion_promedio_pct": ocupacion_promedio(desde, hasta),
        "ocupacion_por_funcion": ocupacion_por_funcion(desde, hasta),
        "ocupacion_por_pelicula": ocupacion_por_pelicula(desde, hasta),
        "ventas_por_genero": ventas_por_genero(desde, hasta),
        "ventas_por_dia": ventas_por_dia(desde, hasta),
        "franjas_horarias": franjas_horarias(desde, hasta),
        "cancelaciones": cancelaciones(desde, hasta),
        "peliculas_mejor_rendimiento": peliculas_mejor_rendimiento(desde, hasta),
    }