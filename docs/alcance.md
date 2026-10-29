# Alcance del proyecto – Cine Paradiso

## Frontend para clientes
* Registro, login y perfil con historial de consumos y películas vistas.
* Cartelera con películas en cartel: sinopsis, póster, duración, clasificación y funciones disponibles.
* Consulta de la capacidad y disponibilidad de butacas de cada sala.
* Compra de entradas: película → función → selección de butacas (libres y ocupadas) → confirmación por email, con bloqueo temporal de 5 minutos.
* Compra de servicios (comida, bebidas, estacionamiento, acceso VIP) dentro de la misma compra.
* Checkout con factura por email y QR de ingreso.
* Cancelación de la compra hasta 2 horas antes de la función.
## Backoffice para administradores
* Carga de películas desde TMDB u OMDb, y su modificación o baja.
* Alta, modificación y baja de funciones, indicando película, sala, local, fecha y hora, y período en que estará disponible.
* Alta, modificación y baja de servicios.
* Dashboards: ocupación por función y por película, ventas por género, franjas horarias más vendidas y cancelaciones.
* Validación de QR en el ingreso a la sala.
## Backend
* API REST en Flask con base de datos MySQL, con todos los endpoints protegidos.
* Control de doble venta mediante transacciones SQL.
* Generación y validación de códigos QR.
