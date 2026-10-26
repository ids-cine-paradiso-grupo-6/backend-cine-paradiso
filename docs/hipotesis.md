Hipótesis y supuestos – Cine Paradiso
## Contexto y objetivo
Cine Paradiso es una empresa de entretenimiento con 3 locales, cada uno con salas de distinta capacidad, que quiere competir con el streaming ofreciendo películas estrenadas años atrás en pantalla grande. Su CTO nos pide una aplicación web que permita comprar entradas de forma ágil, rápida y segura.
Nuestro objetivo es entregar un sistema compuesto por un Frontend para clientes, un Backoffice para administradores y un Backend con base de datos MySQL, todo en Flask, con versionado en GitHub y organización ágil con tablero Kanban. La solución debe estar desplegada, funcional y sin errores críticos.
## Hipótesis centrales
Partimos de que una experiencia de compra simple, sin fricción y con validación por QR reduce el tiempo de compra, evita errores en las salas y le da al cine datos útiles para decidir qué programar. Concretamente:
* H1 – Compra ágil. El flujo es película → función → butacas → confirmación, con pocos pasos y sin obligar a pagar servicios extra.
* H2 – Cero doble venta. Si la reserva de butacas se valida en el backend dentro de una transacción SQL, ninguna butaca puede venderse dos veces para la misma función, aun con compras simultáneas.
* H3 – QR como llave de acceso. Si cada compra genera un QR único que se valida con la función, fecha y estado (usado/cancelado), se elimina el fraude por entradas duplicadas y se agiliza el ingreso a la sala.
* H4 – Cartelera retro atractiva. Si el catálogo se alimenta de una API externa (TMDB u OMDb), el cine puede ofrecer una cartelera amplia de películas de años anteriores sin cargar manualmente cada dato.
* H5 – Servicios como ingreso adicional. Ofrecer comida, bebidas, estacionamiento y acceso VIP dentro de la misma compra aumenta el ticket promedio.
* H6 – Decisiones con datos. Los dashboards de ocupación, ventas por género, franjas horarias y cancelaciones permiten al administrador ajustar la programación y reducir salas vacías.
* H7 – Cancelación controlada. Permitir cancelar hasta un límite de tiempo antes de la función libera butacas para otros clientes sin perjudicar al cine.