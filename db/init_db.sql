CREATE DATABASE IF NOT EXISTS cine_paradiso;
USE cine_paradiso;


CREATE TABLE usuarios (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre_completo VARCHAR(100) NOT NULL,
	email VARCHAR(200) NOT NULL UNIQUE,
	clave VARCHAR(200) NOT NULL,
	rol ENUM('cliente', 'admin') NOT NULL DEFAULT 'cliente'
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

CREATE TABLE generos (
	id INT AUTO_INCREMENT PRIMARY KEY,
	nombre VARCHAR(100) NOT NULL UNIQUE
);