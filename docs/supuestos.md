# Supuestos principales del proyecto

Se establecen los siguientes supuestos operativos y técnicos[cite: 16]:

* **S1 — Supuestos de Operación y Negocio:
* ** Se asume que Cine Paradiso opera inicialmente con 3 centros de entretenimiento con una cantidad fija de salas, y que las políticas del negocio permiten la cancelación de entradas únicamente hasta un tiempo límite determinado antes de la función[cite: 16]. Asimismo, se asume que los clientes están familiarizados con flujos de comercio electrónico estándar (selección, carrito y pago simulado) realizando un registro previo obligatorio pero ágil (mediante email y contraseña) que permita vincular las compras a su historial de usuario[cite: 16].
* **S2 — Supuestos de Concurrencia y Base de Datos:
* ** Se asume que la base de datos MySQL admitirá el control de estados de butacas mediante sentencias SQL explícitas (sin el uso de ORM) y que el manejo de fechas y horas se estandarizará utilizando un único campo de tipo `datetime`, garantizando la consistencia ante accesos concurrentes de múltiples usuarios[cite: 16].
* **S3 — Supuestos de Validación y Acceso:
* ** Se asume que el personal de control en el ingreso a las salas dispondrá de un dispositivo con conectividad a internet capaz de escanear los códigos QR generados y comunicarse en tiempo real con el backend en Flask para validar el estado de la entrada y marcarla como utilizada[cite: 16].
* **S4 — Supuestos de Integración Externa:
* ** Se asume la disponibilidad continua y gratuita de las API externas de películas (como OMDb o TMDB) durante el desarrollo y la evaluación del proyecto, y que la información obtenida (afiches, sinopsis, clasificaciones) se sincronizará de manera correcta con la base de datos local[cite: 16].
* **S5 — Supuestos Tecnológicos y de Infraestructura:
* ** Se asume que toda la arquitectura basada en Flask (Frontend, Backend y Backoffice) se comunicará exclusivamente en el servidor mediante la librería `requests` de Python, cumpliendo con las restricciones de la cátedra de no utilizar llamadas asíncronas desde el navegador ni frameworks de JavaScript externos[cite: 16].
