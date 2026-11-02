# BACKEND

## Auth

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/registro` | Crea un cliente |
| POST | `/auth/confirmar-cuenta` | Marca la cuenta como confirmada |
| POST | `/auth/login` | Rechaza si la cuenta no está confirmada o está inactiva y devuelve un token |
| POST | `/auth/recuperar-clave` | Envía el mail con el enlace. Responde siempre igual (no revela si el email existe) |
| POST | `/auth/restablecer-clave` | Restablece la clave |

## Usuarios
| Método | Ruta | Descripción |
|---|---|---|
| GET | `/usuarios/me` | Perfil del usuario logueado |
| PATCH | `/usuarios/me` | Modifica el perfil |
| GET | `/usuarios` | Lista usuarios |
| GET | `/usuarios/{id}` | Detalle de un usuario |
| POST | `/usuarios` | Crea un usuario (con rol) |
| PATCH | `/usuarios/{id}` | Modifica datos y rol |
| DELETE | `/usuarios/{id}` | Da de baja un usuario |

## Películas y géneros

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/peliculas` | Lista las películas |
| GET | `/peliculas/{id}` | Detalle de una película (sinopsis, póster, duración, clasificación, géneros, tráiler) |
| POST | `/peliculas` | Carga una película (admin) |
| PATCH | `/peliculas/{id}` | Modifica una película (admin) |
| DELETE | `/peliculas/{id}` | Da de baja una película (admin) |
| GET | `/generos` | Lista los géneros |
| POST | `/generos` | Crea un género |

## Locales y salas

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/locales` | Lista los locales (selector de local) |
| GET | `/salas` | Lista las salas y su capacidad |
| POST | `/salas` | Crear una sala (admin) |
| PATCH | `/salas/{id}` | Modifica las salas (admin) |

## Funciones y butacas

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/funciones` | Lista las funciones |
| GET | `/funciones/{id}` | Detalle de una función |
| GET | `/funciones/{id}/butacas` | Butacas libres y ocupadas de la función |
| POST | `/funciones/{id}/bloqueos` | Bloquea butacas por 5 min |
| DELETE | `/funciones/{id}/bloqueos` | Libera el bloqueo del usuario |
| POST | `/funciones` | Crea una función (admin) |
| PATCH | `/funciones/{id}` | Modifica una función (admin) |
| DELETE | `/funciones/{id}` | Da de baja una función (admin) |

## Servicios

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/servicios` | Lista los servicios |
| POST | `/servicios` | Crea un servicio (admin) |
| PATCH | `/servicios/{id}` | Modifica un servicio (admin) |
| DELETE | `/servicios/{id}` | Da de baja un servicio (admin) |

## Compras

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/compras` | Crea la compra, genera el QR y envía la factura por mail |
| GET | `/compras` | Historial de compras del cliente |
| GET | `/compras/{id}` | Detalle de una compra |
| PATCH | `/compras/{id}/estado` | Cancela la compra (hasta cierto tiempo antes de la función) |
| POST | `/compras/validar` | Valida el QR en la sala y lo marca como usado (admin) |

## Estadísticas (admin)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/estadisticas` | Estadisticas generales(funcion, peliculas, ventas, franjas horarias y cancelaciones |

# FRONTEND

## CLIENTE

## Peliculas (Proximamente)

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/` | Cartelera | `GET /peliculas` |
| GET | `/proximamente` | Películas próximas a estrenarse | `GET /peliculas` |
| GET | `/pelicula/<id>` | Detalle de la película | `GET /peliculas/{id}`, `GET /funciones` |

## Funciones y Butacas

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/funcion/<id>/butacas` | Mapa de butacas libres y ocupadas | `GET /funciones/{id}/butacas` |
| POST | `/funcion/<id>/butacas` | Guarda las butacas elegidas | `POST /funciones/{id}/bloqueos` |

## Servicios

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/servicios` | Elegir servicios | `GET /servicios` |
| POST | `/servicios` | Guarda los servicios elegidos | (sesión de Flask) |

## Compras & Checkout

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/checkout` | Resumen de la compra | (sesión de Flask) |
| POST | `/checkout` | Confirma la compra | `POST /compras` |
| GET | `/compra/<id>` | Confirmación con QR | `GET /compras/{id}` |
| POST | `/compra/<id>/cancelar` | Cancela la compra | `PATCH /compras/{id}/estado` |
| GET | `/mis-compras` | Historial de consumos y películas vistas | `GET /compras` |

## Auth (Login/Out, Registro, Confirmar cuenta, Recuperar/Restablecer clave)

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/login` | Muestra el modal de inicio de sesión | (ninguno) |
| POST | `/login` | Inicia sesión | `POST /auth/login` |
| GET/POST | `/registro` | Muestra el modal de registro y crea el usuario | `POST /auth/registro` |
| POST | `/logout` | Cierra sesión | (sesión de Flask) |
| GET | `/confirmar-cuenta/<token>` | Confirma la cuenta | `POST /auth/confirmar-cuenta` |
| GET/POST | `/recuperar-clave` | Recupera la clave pidiendo el email | `POST /auth/recuperar-clave` |
| GET/POST | `/restablecer-clave/<token>` | Nueva clave | `POST /auth/restablecer-clave` |

## Usuarios

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/perfil` | Datos del cliente | `GET /usuarios/me` |
| POST | `/perfil` | Modifica los datos | `PATCH /usuarios/me` |

## BACKOFFICE (ADMIN)

## Login/Out

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET/POST | `/admin/login` | Login (verifica el rol de admin) | `POST /auth/login` |
| POST | `/admin/logout` | Cierra la sesión | (Sesión de Flask) |


## Estadisticas

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin` | Dashboards | `GET /estadisticas/...` |

## Usuarios

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin/usuarios` | Lista y búsqueda de usuarios | `...` |
| GET/POST | `/admin/usuarios/nuevo` | Alta de un usuario | `...` |
| GET/POST | `/admin/usuarios/<id>/editar` | Editar un usuario por id (datos y rol) | `...` |
| POST | `/admin/usuarios/<id>/baja` | Baja de un usuario | `...` |

## Peliculas

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin/peliculas` | Lista de películas | `GET /peliculas` |
| GET/POST | `/admin/peliculas/<id>/editar` | Modifica la película | `PATCH /peliculas/{id}` |
| POST | `/admin/peliculas/<id>/baja` | Da de baja la película | `DELETE /peliculas/{id}` |

## Funciones

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin/funciones` | Lista de funciones | `GET /funciones` |
| GET/POST | `/admin/funciones/nueva` | Crea una función | `POST /funciones` |
| GET/POST | `/admin/funciones/<id>/editar` | Modifica una función | `PATCH /funciones/{id}` |
| POST | `/admin/funciones/<id>/baja` | Da de baja una función | `DELETE /funciones/{id}` |

## Salas y Locales

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin/salas` | Lista de salas y locales | `GET /salas`, `GET /locales` |
| POST | `/admin/salas/nueva` | Crea una sala | `POST /salas` |
| POST | `/admin/salas/<id>/editar` | Modifica una sala | `PATCH /salas/{id}` |

## Servicios

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin/servicios` | Lista de servicios | `GET /servicios` |
| GET/POST | `/admin/servicios/nuevo` | Crea un servicio | `POST /servicios` |
| GET/POST | `/admin/servicios/<id>/editar` | Modifica un servicio | `PATCH /servicios/{id}` |
| POST | `/admin/servicios/<id>/baja` | Da de baja un servicio | `DELETE /servicios/{id}` |

## Validar (Compras)

| Método | Ruta | Descripción | Endpoint del backend que usa |
|---|---|---|---|
| GET | `/admin/validar` | Pantalla para ingresar o escanear el QR | (ninguno) |
| POST | `/admin/validar` | Valida el QR y lo marca como usado | `POST /compras/validar` |
