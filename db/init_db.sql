CREATE DATABASE IF NOT EXISTS cine_paradiso;
USE cine_paradiso;


CREATE TABLE usuarios (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre_completo VARCHAR(100) NOT NULL,
	email VARCHAR(200) NOT NULL UNIQUE,
	clave VARCHAR(200) NOT NULL,
	rol VARCHAR(100) NOT NULL DEFAULT 'cliente',
	token_verificacion VARCHAR(255) NULL,
	token_sesion VARCHAR(255) NULL,
	cuenta_confirmada BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE locales (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre VARCHAR(100) NOT NULL UNIQUE,
	direccion VARCHAR(100) NOT NULL UNIQUE,
	telefono VARCHAR(30)
);

CREATE TABLE salas (
	id INT AUTO_INCREMENT PRIMARY KEY,
	local_id INT NOT NULL,
	nombre VARCHAR(100) NOT NULL,
    UNIQUE (local_id, nombre),
	FOREIGN KEY (local_id) REFERENCES locales(id) ON DELETE CASCADE
);


CREATE TABLE butacas (
	id INT AUTO_INCREMENT PRIMARY KEY,
	sala_id INT NOT NULL,
	fila CHAR(1) NOT NULL,
	numero INT NOT NULL,
	UNIQUE (sala_id, fila, numero),
	FOREIGN KEY (sala_id) REFERENCES salas(id) ON DELETE CASCADE
);


CREATE TABLE generos (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE peliculas (
	id INT AUTO_INCREMENT PRIMARY KEY,
	imdb_id VARCHAR(50),
	titulo VARCHAR(200) NOT NULL UNIQUE,
	sinopsis TEXT,
	duracion_min INT NOT NULL,
	clasificacion VARCHAR(100),
	poster_url VARCHAR(500),
	fecha_estreno DATE,
	activa BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE pelicula_genero (
	pelicula_id INT NOT NULL,
	genero_id INT NOT NULL,
	PRIMARY KEY (pelicula_id, genero_id),
	FOREIGN KEY (pelicula_id) REFERENCES peliculas(id) ON DELETE CASCADE,
	FOREIGN KEY (genero_id) REFERENCES generos(id) ON DELETE CASCADE
);

CREATE TABLE funciones (
	id INT AUTO_INCREMENT PRIMARY KEY,
	sala_id INT NOT NULL,
	pelicula_id INT NOT NULL,
	fecha_hora DATETIME NOT NULL,
	precio DECIMAL(10, 2) NOT NULL,
	idioma VARCHAR(20) NOT NULL DEFAULT 'Espanol',
	UNIQUE (sala_id, fecha_hora),
	FOREIGN KEY (sala_id) REFERENCES salas(id),
	FOREIGN KEY (pelicula_id) REFERENCES peliculas(id) ON DELETE CASCADE
);


CREATE TABLE reservas (
	id INT AUTO_INCREMENT PRIMARY KEY,
	usuario_id INT NOT NULL,
	funcion_id INT NOT NULL,
	total DECIMAL(10, 2) NOT NULL,
	estado VARCHAR(100) NOT NULL DEFAULT 'pendiente',
	fecha_reserva DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
	expira_en DATETIME NULL,
	FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
	FOREIGN KEY (funcion_id) REFERENCES funciones(id),
	UNIQUE (id, funcion_id)
);


CREATE TABLE entradas (
	id INT AUTO_INCREMENT PRIMARY KEY,
	reserva_id INT NOT NULL,
	funcion_id INT NOT NULL,
	butaca_id INT NOT NULL,
	qr_codigo VARCHAR (255) NULL UNIQUE,
	estado VARCHAR(100) NOT NULL DEFAULT 'valida',
	fecha_uso DATETIME NULL,
	UNIQUE (funcion_id, butaca_id),
	FOREIGN KEY (reserva_id, funcion_id) REFERENCES reservas(id, funcion_id) ON DELETE CASCADE,
	FOREIGN KEY (butaca_id) REFERENCES butacas(id)
);


CREATE TABLE servicios (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre VARCHAR(200) NOT NULL UNIQUE,
	descripcion TEXT,
	precio DECIMAL(10, 2) NOT NULL,
	tipo VARCHAR(100) NOT NULL,
	disponible BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE reserva_servicios (
	id INT AUTO_INCREMENT PRIMARY KEY,
	reserva_id INT NOT NULL,
	servicio_id INT NOT NULL,
	cantidad INT NOT NULL DEFAULT 1,
	subtotal DECIMAL (10, 2) NOT NULL,
	FOREIGN KEY (reserva_id) REFERENCES reservas(id) ON DELETE CASCADE,
	FOREIGN KEY (servicio_id) REFERENCES servicios(id)
);

INSERT INTO locales (nombre, direccion, telefono) VALUES
	('Cine Paradiso Unicenter', 'Parana 3745, San Isidro', '011 0912-2018'),
	('Cine Paradiso Abasto', 'Av. Corrientes 3247, CABA', '011 1812-2022'),
	('Cine Paradiso Caballito', 'Antezana 247, CABA', '011 1234-5678');


INSERT INTO salas (local_id, nombre) VALUES
	(1, 'Sala 1'),
    (1, 'Sala 2'),
    (1, 'Sala 3'),
    (2, 'Sala 1'),
    (2, 'Sala 2'),
    (3, 'Sala 1'),
    (3, 'Sala 2');


INSERT INTO butacas (sala_id, fila, numero)   
SELECT salas.id, f.fila, n.numero   
FROM salas                                                
CROSS JOIN (                                  
    SELECT 'A' AS fila                         
    UNION ALL SELECT 'B'                       
    UNION ALL SELECT 'C'                       
    UNION ALL SELECT 'D'                      
    UNION ALL SELECT 'E'                       
) f                                            
CROSS JOIN (                                   
    SELECT 1 AS numero                        
    UNION ALL SELECT 2                         
    UNION ALL SELECT 3                         
    UNION ALL SELECT 4                         
    UNION ALL SELECT 5                        
) n;

INSERT INTO servicios (nombre, descripcion, precio, tipo) VALUES
    ('Combo Pochoclo Grande + 2 Gaseosas', 'Balde gigante de pochoclo y dos vasos de 500ml', 10000.00, 'comida'),
    ('Nachos con Queso', 'Porcion de nachos crujientes con dip de queso cheddar caliente', 8000.00, 'comida'),
    ('Estacionamiento por Funcion', 'Estacionamiento cubierto exclusivo dentro del complejo', 2000.00, 'estacionamiento'),
    ('Acceso VIP Sala Lounge', 'Acceso a la sala de espera preferencial con bebidas de cortesia', 15000.00, 'vip'),
    ('Agua Mineral 500ml', 'Botella de agua mineral sin gas', 1500.00, 'bebida');

INSERT INTO usuarios (nombre_completo, email, clave, rol, cuenta_confirmada) VALUES(
	'Administrador',
	'admin@cineparadiso.com',
	'$2b$12$jJ26BxGj9WyDilo0K9Ur3OsX9bsi/5SE5bGmHvNp2DCB7ZFaJ1fDW',
	'admin',
	1
);