# **PRODUCT BACKLOG Y ALCANCE DEL PROYECTO EQUIPO 6 \- LOS HACKERS** 

# **Sistema de Venta de Entradas de Cine – Cine Paradiso**

Materia: Introducción al Desarrollo de Software (Cátedra Lanzillotta \- 2do Cuatrimestre 2026\)

# **1\. Alcance del Proyecto**

# **En Alcance (In-Scope)**

* **Gestión de Usuarios y Autenticación:** Registro, inicio de sesión, manejo de roles (Administrador y Cliente) y perfil de usuario con historial de consumos.  
* **Cartelera y Catálogo:** Cartelera interactiva con películas, sinopsis, afiche, duración, clasificación y funciones disponibles, consumiendo datos de una API externa (OMDb / TMDB).  
* **Proceso de Compra y Servicios:** Selección de película, función y mapa de butacas (libres/ocupadas). Selección de servicios adicionales (pochoclos, bebidas, estacionamiento, VIP) y proceso de checkout.  
* **Notificaciones y Códigos QR:** Confirmación de compra y factura enviadas por e-mail con un código QR único para acceso a la sala, incluyendo funcionalidad de cancelación dentro de un margen de tiempo.  
* **Backoffice de Administración:** ABM de películas, salas, locales, horarios y servicios. Dashboard estadístico de ocupación, ventas por género, franjas horarias y cancelaciones.  
* **Validación de Ingreso:** Módulo de escaneo/validación de QR para verificar la validez de la entrada y marcarla como utilizada.  
* **Arquitectura y Tecnología:** Backend Flask con MySQL (SQL explícito, sin ORM), Frontend Flask con consumo vía librería **requests**, diseño web responsive.

# **Fuera de Alcance (Out-of-Scope)**

* **Pasarelas de pago reales en entornos de producción.**.

* Funcionalidades **opcionales deseables** (reseñas post validación, PDFs de reportes, Docker) sujetas a **disponibilidad de tiempo** tras el **backlog obligatorio**.

# **3\. Product Backlog**

| ID | Épica | Historia de Usuario / Descripción | Prioridad | Criterios de Aceptación |
| :---- | :---- | :---- | :---- | :---- |
| **US-01** | Autenticación | Como usuario quiero registrarme e iniciar sesión para acceder a las funciones correspondientes a mi rol (Cliente/Admin). | Alta | Autenticación con sesiones seguras, validación de contraseñas con hash y derivación según rol. |
| **US-02** | Catálogo / Cartelera | Como cliente quiero consultar la cartelera para ver las películas disponibles y sus funciones. | Alta | Muestra de afiche, sinopsis, duración, clasificación y horarios. Datos enriquecidos desde API externa. |
| **US-03** | Selección de Asientos | Como cliente quiero elegir mis butacas en un mapa dinámico para asegurar mi ubicación. | Alta | Visualización en tiempo real de butacas ocupadas y libres. Imposibilidad estricta de doble reserva. |
| **US-04** | Servicios Adicionales | Como cliente quiero agregar alimentos, bebidas o parking a mi compra. | Media | Listado de servicios con precios adicionales al carrito de compra. |
| **US-05** | Checkout y QR | Como cliente quiero finalizar la compra y recibir por e-mail la factura y mi código QR de acceso. | Alta | Registro de la compra en la BD, generación de QR con datos de la función y envío de e-mail de confirmación. |
| **US-06** | Cancelación | Como cliente quiero poder cancelar mi entrada si no puedo asistir. | Media | Botón de cancelación activo únicamente hasta 2 horas antes de la función. Liberación inmediata de butacas. |
| **US-07** | Perfil de Usuario | Como cliente quiero ver mi historial de compras y películas vistas. | Baja | Listado histórico en el perfil con detalles de funciones y consumos previos. |
| **US-08** | Backoffice: Cine | Como administrador quiero gestionar (ABM) las películas, salas, locales y funciones. | Alta | Formularios completos para dar de alta/modificar/dar de baja la oferta de funciones y salas. |
| **US-09** | Backoffice: Servicios | Como administrador quiero gestionar el catálogo de servicios adicionales. | Media | ABM de productos y servicios aplicables a todas las salas. |
| **US-10** | Control de Acceso | Como operador quiero escanear el código QR para validar el ingreso a la sala. | Alta | Verificación de validez, control de fecha/hora, verificación de uso/cancelación y marcado de QR como consumido. |
| **US-11** | Dashboards | Como administrador quiero ver métricas de ocupación, ventas por género, horarios y cancelaciones. | Media | Gráficos e indicadores clave en tiempo real en el panel de administración. |

