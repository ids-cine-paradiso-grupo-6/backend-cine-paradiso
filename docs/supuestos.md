# Supuestos – Cine Paradiso

Se establecen los siguientes supuestos de negocio, técnicos y de uso. Son condiciones que damos por ciertas para planificar y desarrollar el proyecto; las decisiones de diseño y los requisitos de la cátedra se detallan en el alcance y en la documentación técnica.

## 1. Supuestos de negocio

**S1 – Estructura del cine.** Cine Paradiso opera con 3 locales y una cantidad fija de salas por local. Cada sala tiene una capacidad fija de butacas, identificadas por fila y número, con una distribución rectangular (filas x columnas).

**S2 – Funciones.** Una función es una película proyectada en una sala, con fecha y hora de inicio. Una sala no puede tener dos funciones superpuestas, y cada función tiene su propio estado de butacas.

**S3 – Precios.** El precio de la entrada es único por función. No se contemplan descuentos, promociones, cupones ni tipos de entrada diferenciados; el acceso VIP se ofrece como un servicio adicional.

**S4 – Pago simulado.** El checkout confirma la compra y genera la factura, pero no se integra una pasarela de pago real. No se contemplan reembolsos.

**S5 – Cancelaciones.** La cancelación es total (se cancela la compra completa, no butacas sueltas) y solo se permite hasta 2 horas antes de la función. Los servicios asociados se cancelan junto con las entradas.

**S6 – Servicios.** Existe un único catálogo de servicios (comida, bebidas, estacionamiento, acceso VIP), disponible para todas las salas y locales. Los servicios son opcionales y nunca obligan a pagar de más.

**S7 – Catálogo de películas.** Existe un único catálogo de películas compartido por los 3 locales. Lo que varía entre locales es la cartelera (qué funciones se ofrecen en cada sala).

## 2. Supuestos de usuarios y roles

**S8 – Registro previo.** Los clientes deben registrarse antes de comprar (email y contraseña), lo que permite vincular las compras a su historial y perfil. El registro es simple y ágil.

**S9 – Roles.** Cada usuario tiene un único rol: cliente o administrador. El acceso al Backoffice está restringido al rol administrador.

**S10 – Dispositivos y conectividad.** Los clientes acceden desde celular, tablet o PC con conexión a internet y poseen un email válido y accesible.

## 3. Supuestos de concurrencia y base de datos

**S11 – Transacciones.** MySQL soporta transacciones con bloqueo de filas, lo que permite evitar la doble venta de butacas (H2) y gestionar los bloqueos temporales (H8). Las consultas se realizan con sentencias SQL explícitas.

**S12 – Bloqueo temporal.** Al preseleccionar butacas se bloquean durante 5 minutos (parámetro configurable). Cada cliente tiene un único bloqueo activo a la vez: si elige otra función, el bloqueo anterior se libera. Los bloqueos vencidos se ignoran al consultar la disponibilidad, sin necesidad de un proceso en segundo plano.

**S13 – Fecha y hora.** Se usa una única zona horaria (Argentina) para los 3 locales y un único campo DATETIME para fecha y hora, nunca dos campos separados.

## 4. Supuestos de validación y acceso a la sala

**S14 – Contenido del QR.** Cada compra genera un único QR con un identificador único de la compra completa, que incluye las entradas y los servicios adquiridos (bebidas, comida, estacionamiento, acceso VIP). El QR no contiene datos personales. La validación consulta al backend, que verifica función, fecha y estado (usado/cancelado) y devuelve el detalle de lo comprado, de modo que el personal puede confirmar también los servicios incluidos.

**S15 – Control de ingreso.** El personal de control dispone de un dispositivo con conexión a internet y cámara para escanear los QR y validarlos en tiempo real contra el backend. Si la cámara falla, puede ingresar el código manualmente. Una entrada validada queda marcada como utilizada y no puede volver a usarse.

## 5. Supuestos de integración externa

**S16 – API de películas.** Las API gratuitas de películas (TMDB u OMDb) están disponibles durante el desarrollo y la evaluación. Los datos de cada película (póster, sinopsis, duración, clasificación) se guardan en la base local al cargarla desde el Backoffice, por lo que la cartelera no depende de la API en cada visita.

**S17 – Envío de emails.** La confirmación de compra, el QR y la factura se envían por email desde una cuenta de correo creada para el proyecto. Además, el QR queda disponible en el perfil del cliente por si el email no llega.

## 6. Supuestos tecnológicos y de infraestructura

**S18 – Arquitectura.** Frontend y Backend son aplicaciones Flask independientes. El Backoffice, restringido a administradores, también consume el Backend. Toda comunicación entre aplicaciones se realiza desde Python con la librería requests y en formato JSON, sin peticiones iniciadas desde el navegador.

**S19 – Seguridad.** Todos los endpoints del Backend están protegidos con autenticación y control de rol.

**S20 – Interfaz responsive.** Para el acceso desde dispositivos móviles se opta por un sitio web responsive (celulares y tablets).
