import io
from datetime import datetime

from flask import current_app, render_template
from flask_mail import Message
import qrcode

from src.extensions import mail


DIAS_SEMANA = [
    "Lunes", "Martes", "Miércoles", "Jueves",
    "Viernes", "Sábado", "Domingo"
]

MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]


def _enviar_mensaje(
    asunto,
    destinatarios,
    cuerpo_html,
    adjuntos=None,
    imagenes_inline=None,
):
    """Función base interna para enviar un mail.

    adjuntos:
        Lista de tuplas (nombre_archivo, contenido_bytes, mimetype).

    imagenes_inline:
        Lista de tuplas (nombre_archivo, contenido_bytes, mimetype, content_id).

    Las imágenes inline se incorporan al HTML mediante CID.
    """

    if not destinatarios:
        return False

    msg = Message(
        subject=asunto,
        recipients=destinatarios,
        html=cuerpo_html,
    )

    # Imágenes incrustadas en el cuerpo HTML.
    # OJO: en Flask-Mail, `headers` debe ser un diccionario (no una lista de tuplas).
    if imagenes_inline:
        for nombre, contenido, mimetype, content_id in imagenes_inline:
            msg.attach(
                filename=nombre,
                content_type=mimetype,
                data=contenido,
                disposition="inline",
                headers={
                    "Content-ID": f"<{content_id}>",
                },
            )

    # Archivos adjuntos normales.
    if adjuntos:
        for nombre, contenido, mimetype in adjuntos:
            msg.attach(
                filename=nombre,
                content_type=mimetype,
                data=contenido,
            )

    try:
        mail.send(msg)
        return True

    except Exception as e:
        current_app.logger.error(
            f"Error al enviar mail a {destinatarios}: {e}"
        )
        return False


def _generar_qr_png(texto):
    """Genera un PNG del QR en memoria y devuelve los bytes."""

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=4,
    )

    qr.add_data(texto)
    qr.make(fit=True)

    imagen = qr.make_image(
        fill_color="black",
        back_color="white",
    )

    buffer = io.BytesIO()
    imagen.save(buffer, format="PNG")
    buffer.seek(0)

    return buffer.getvalue()


def _formatear_precio(valor):
    """$12.000 con punto de miles, sin decimales si es entero."""

    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return "$0"

    if numero.is_integer():
        return f"${int(numero):,}".replace(",", ".")

    return (
        f"${numero:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def _formatear_fecha_funcion(fecha_hora):
    """'Sábado 14/11/2026 · 20:30' a partir de un datetime."""

    if not isinstance(fecha_hora, datetime):
        if isinstance(fecha_hora, str):
            try:
                fecha_hora = datetime.strptime(
                    fecha_hora,
                    "%Y-%m-%d %H:%M:%S",
                )
            except (ValueError, TypeError):
                return str(fecha_hora or "")
        else:
            return ""

    dia_semana = DIAS_SEMANA[fecha_hora.weekday()]

    return (
        f"{dia_semana} "
        f"{fecha_hora.strftime('%d/%m/%Y')} · "
        f"{fecha_hora.strftime('%H:%M')}"
    )


def _formatear_nombre(nombre):
    """Devuelve el nombre capitalizado. Si viene vacío, 'cliente'."""

    if not nombre:
        return "cliente"

    return str(nombre).strip().title()


def _formatear_fecha_registro(fecha):
    """'15 de noviembre de 2026' a partir de un datetime."""

    if isinstance(fecha, str):
        try:
            fecha = datetime.strptime(
                fecha,
                "%Y-%m-%d %H:%M:%S",
            )
        except (ValueError, TypeError):
            return ""

    if not isinstance(fecha, datetime):
        return ""

    return (
        f"{fecha.day} de "
        f"{MESES[fecha.month - 1]} de "
        f"{fecha.year}"
    )


def enviar_confirmacion_cuenta(
    email_destino,
    nombre_usuario,
    url_login,
    fecha_registro=None,
):
    """Mail de bienvenida y confirmación de cuenta.

    Usa templates/emails/creacion_cuenta.html.
    Variables: nombre, url_login, email, fecha_registro_txt.
    """

    nombre_fmt = _formatear_nombre(nombre_usuario)

    asunto = f"¡Bienvenido a Cine Paradiso, {nombre_fmt}!"

    html = render_template(
        "emails/creacion_cuenta.html",
        nombre=nombre_fmt,
        url_login=url_login,
        email=email_destino,
        fecha_registro_txt=_formatear_fecha_registro(fecha_registro),
    )

    return _enviar_mensaje(
        asunto,
        [email_destino],
        html,
    )


def enviar_recuperacion_clave(
    email_destino,
    nombre_usuario,
    url_login,
):
    """Mail para restablecer contraseña.

    Usa templates/emails/recuperacion_cuenta.html.
    Variables: nombre, url_login, email.
    """

    nombre_fmt = _formatear_nombre(nombre_usuario)

    asunto = "Recuperación de contraseña - Cine Paradiso"

    html = render_template(
        "emails/recuperacion_cuenta.html",
        nombre=nombre_fmt,
        url_login=url_login,
        email=email_destino,
    )

    return _enviar_mensaje(
        asunto,
        [email_destino],
        html,
    )


def enviar_ticket_compra(
    email_destino,
    nombre_usuario,
    compra,
    url_ver_compra,
):
    """Mail post-compra con QR incrustado y adjunto por cada entrada.

    compra:
        Diccionario devuelto por obtener_compra():
        id, total, entradas[], servicios[], funcion{}.

    url_ver_compra:
        Link al detalle de la compra en el frontend.
    """

    asunto = (
        f"Tu entrada para Cine Paradiso - Compra #{compra['id']}"
    )

    adjuntos = []
    imagenes_inline = []
    qrs_entradas = []

    for idx, entrada in enumerate(compra.get("entradas") or [], start=1):
        codigo_qr = (
            entrada.get("qr_codigo")
            or f"CP-{compra['id']}-{entrada.get('id', idx)}"
        )
        fila = entrada.get("fila", "")
        numero = entrada.get("numero", "")
        butaca_txt = (
            f"{fila}{numero}" if (fila or numero) else f"Entrada {idx}"
        )
        cid = f"qr_entrada_{idx}"
        nombre_archivo = f"qr_{butaca_txt}_{idx}.png"

        try:
            png = _generar_qr_png(codigo_qr)
            png_bytes = png.getvalue() if hasattr(png, "getvalue") else png

            # Se incorpora dentro del HTML mediante CID.
            imagenes_inline.append(
                (
                    nombre_archivo,
                    png_bytes,
                    "image/png",
                    cid,
                )
            )

            # Se conserva también como archivo adjunto descargable.
            adjuntos.append(
                (
                    nombre_archivo,
                    png_bytes,
                    "image/png",
                )
            )

            qrs_entradas.append({
                "id_entrada": entrada.get("id"),
                "butaca": butaca_txt,
                "codigo": codigo_qr,
                "cid": cid,
                "archivo": nombre_archivo,
            })

        except Exception as e:
            current_app.logger.error(
                f"No se pudo generar el QR para la compra "
                f"{compra['id']} (entrada {idx}): {e}"
            )

    # Datos de la función.
    funcion = compra.get("funcion") or {}

    titulo_pelicula = (
        funcion.get("titulo_pelicula") or "Función"
    )

    fecha_funcion_txt = (
        _formatear_fecha_funcion(
            funcion.get("fecha_hora")
        ) or "-"
    )

    local_sala_txt = " · ".join(
        filter(
            None,
            [
                funcion.get("nombre_local"),
                funcion.get("nombre_sala"),
            ],
        )
    ) or "-"

    # Butacas.
    entradas_txt = ", ".join(
        f"{e.get('fila', '')}{e.get('numero', '')}"
        for e in compra.get("entradas", [])
    ) or "-"

    # Servicios.
    servicios_txt = []

    for s in compra.get("servicios", []):
        servicios_txt.append({
            "cantidad": s.get("cantidad", 0),
            "nombre": s.get("nombre", ""),
            "subtotal": s.get("subtotal", 0),
            "subtotal_fmt": _formatear_precio(
                s.get("subtotal", 0)
            ),
        })

    # Código principal del QR (por compatibilidad).
    codigo_principal = (
        qrs_entradas[0]["codigo"] if qrs_entradas else "-"
    )

    # Cantidad de entradas y subtotal.
    cantidad_entradas = len(
        compra.get("entradas", [])
    )

    precio_unitario = float(
        funcion.get("precio") or 0
    )

    subtotal_entradas = (
        precio_unitario * cantidad_entradas
    )

    subtotal_entradas_fmt = _formatear_precio(
        subtotal_entradas
    )

    # Número de factura.
    numero_factura = (
        f"0001-{int(compra['id']):08d}"
    )

    html = render_template(
        "emails/confirmacion_compra.html",
        nombre=_formatear_nombre(nombre_usuario),
        compra=compra,
        titulo_pelicula=titulo_pelicula,
        fecha_funcion_txt=fecha_funcion_txt,
        local_sala_txt=local_sala_txt,
        entradas_txt=entradas_txt,
        cantidad_entradas=cantidad_entradas,
        subtotal_entradas_fmt=subtotal_entradas_fmt,
        servicios_txt=servicios_txt,
        total_fmt=_formatear_precio(
            compra.get("total", 0)
        ),
        codigo_principal=codigo_principal,
        qrs_entradas=qrs_entradas,
        numero_factura=numero_factura,
        url_ver_compra=url_ver_compra,
        qr_disponible=bool(qrs_entradas),
    )

    return _enviar_mensaje(
        asunto,
        [email_destino],
        html,
        adjuntos=adjuntos,
        imagenes_inline=imagenes_inline,
    )