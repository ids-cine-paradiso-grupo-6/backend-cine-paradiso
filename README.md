# 🎬 Cine Paradiso - Backend API

Esta es la API RESTful construida con Flask y MySQL para el sistema de gestión del Cine Paradiso. Provee todos los endpoints necesarios tanto para la aplicación cliente (cartelera, compra de entradas, perfiles) como para el panel administrativo (Backoffice).

## 🚀 Tecnologías Utilizadas

* **Python 3.x**
* **Flask** (Microframework web)
* **MySQL** (Base de datos relacional)
* **mysql-connector-python** / **PyMySQL** (Driver de base de datos)

## 🏗️ Arquitectura del Proyecto

El backend está estructurado utilizando un patrón de diseño en capas para asegurar la escalabilidad y el mantenimiento del código:

* `/routes`: Controladores que exponen los endpoints (URLs) usando Flask Blueprints.
* `/services`: Capa de lógica de negocio e interacción directa con la base de datos MySQL (consultas SQL).
* `/validators`: Funciones encargadas de sanitizar y validar los payloads (JSON) entrantes antes de procesarlos.
* `app.py`: Punto de entrada principal de la aplicación donde se registran los Blueprints.
* `init_db.sql`: Script de creación de tablas y datos semilla.

## ⚙️ Instalación y Configuración Local

Sigue estos pasos para levantar el entorno de desarrollo en tu máquina local.

### 1. Clonar el repositorio
```bash
git clone <url-del-repositorio>
cd backend
```

### 2. Crear y activar el entorno virtual
```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar la Base de Datos
1. Asegúrate de tener MySQL corriendo en tu máquina (XAMPP, Docker o nativo).
2. Ejecuta el script `init_db.sql` en tu gestor de base de datos (phpMyAdmin, MySQL Workbench, DBeaver) para crear la base de datos `cine_paradiso` y poblarla con los datos iniciales.
3. Modifica las credenciales de conexión en tu código (o a través de un archivo `.env` si está configurado) para que coincidan con tu usuario y contraseña de MySQL local.

### 5. Ejecutar la aplicación
```bash
python app.py
```
El servidor debería estar corriendo en `http://127.0.0.1:5000`.

## 📍 Resumen de Endpoints Principales

La API está dividida en los siguientes dominios (CRUD completo disponible para el rol Admin):

* **🔐 Auth & Usuarios:** Registro, login, recuperación de clave y gestión de perfiles (`/auth`, `/usuarios`).
* **🎞️ Películas & Géneros:** Cartelera, detalles y ABM de películas (`/peliculas`, `/generos`).
* **🏢 Locales & Salas:** Gestión de complejos y salas de cine (`/locales`, `/salas`).
* **🍿 Servicios:** Catálogo de snacks, bebidas y extras VIP (`/servicios`).
* **🎟️ Funciones & Butacas:** Horarios, disponibilidad de asientos en tiempo real y bloqueo temporal de butacas durante el checkout (`/funciones`, `/funciones/{id}/butacas`, `/funciones/{id}/bloqueos`).
* **💳 Compras:** Generación de reservas, validación de códigos QR y cancelación de transacciones (`/compras`).
* **📊 Estadísticas:** Dashboards administrativos de ventas y ocupación (`/estadisticas`).

> **Nota para Postman:** Todos los endpoints que requieren datos aceptan y devuelven formato `application/json`. Asegúrate de configurar este Header al realizar peticiones `POST` o `PATCH`.
