-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 03-11-2026 a las 00:34:22
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `cine_paradiso`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `butacas`
--

CREATE TABLE `butacas` (
  `id` int(11) NOT NULL,
  `sala_id` int(11) NOT NULL,
  `fila` char(1) NOT NULL,
  `numero` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `butacas`
--

INSERT INTO `butacas` (`id`, `sala_id`, `fila`, `numero`) VALUES
(1, 1, 'A', 1),
(6, 1, 'A', 2),
(11, 1, 'A', 3),
(16, 1, 'A', 4),
(21, 1, 'A', 5),
(2, 1, 'B', 1),
(7, 1, 'B', 2),
(12, 1, 'B', 3),
(17, 1, 'B', 4),
(22, 1, 'B', 5),
(3, 1, 'C', 1),
(8, 1, 'C', 2),
(13, 1, 'C', 3),
(18, 1, 'C', 4),
(23, 1, 'C', 5),
(4, 1, 'D', 1),
(9, 1, 'D', 2),
(14, 1, 'D', 3),
(19, 1, 'D', 4),
(24, 1, 'D', 5),
(5, 1, 'E', 1),
(10, 1, 'E', 2),
(15, 1, 'E', 3),
(20, 1, 'E', 4),
(25, 1, 'E', 5),
(26, 2, 'A', 1),
(31, 2, 'A', 2),
(36, 2, 'A', 3),
(41, 2, 'A', 4),
(46, 2, 'A', 5),
(27, 2, 'B', 1),
(32, 2, 'B', 2),
(37, 2, 'B', 3),
(42, 2, 'B', 4),
(47, 2, 'B', 5),
(28, 2, 'C', 1),
(33, 2, 'C', 2),
(38, 2, 'C', 3),
(43, 2, 'C', 4),
(48, 2, 'C', 5),
(29, 2, 'D', 1),
(34, 2, 'D', 2),
(39, 2, 'D', 3),
(44, 2, 'D', 4),
(49, 2, 'D', 5),
(30, 2, 'E', 1),
(35, 2, 'E', 2),
(40, 2, 'E', 3),
(45, 2, 'E', 4),
(50, 2, 'E', 5),
(51, 3, 'A', 1),
(56, 3, 'A', 2),
(61, 3, 'A', 3),
(66, 3, 'A', 4),
(71, 3, 'A', 5),
(52, 3, 'B', 1),
(57, 3, 'B', 2),
(62, 3, 'B', 3),
(67, 3, 'B', 4),
(72, 3, 'B', 5),
(53, 3, 'C', 1),
(58, 3, 'C', 2),
(63, 3, 'C', 3),
(68, 3, 'C', 4),
(73, 3, 'C', 5),
(54, 3, 'D', 1),
(59, 3, 'D', 2),
(64, 3, 'D', 3),
(69, 3, 'D', 4),
(74, 3, 'D', 5),
(55, 3, 'E', 1),
(60, 3, 'E', 2),
(65, 3, 'E', 3),
(70, 3, 'E', 4),
(75, 3, 'E', 5),
(76, 4, 'A', 1),
(81, 4, 'A', 2),
(86, 4, 'A', 3),
(91, 4, 'A', 4),
(96, 4, 'A', 5),
(77, 4, 'B', 1),
(82, 4, 'B', 2),
(87, 4, 'B', 3),
(92, 4, 'B', 4),
(97, 4, 'B', 5),
(78, 4, 'C', 1),
(83, 4, 'C', 2),
(88, 4, 'C', 3),
(93, 4, 'C', 4),
(98, 4, 'C', 5),
(79, 4, 'D', 1),
(84, 4, 'D', 2),
(89, 4, 'D', 3),
(94, 4, 'D', 4),
(99, 4, 'D', 5),
(80, 4, 'E', 1),
(85, 4, 'E', 2),
(90, 4, 'E', 3),
(95, 4, 'E', 4),
(100, 4, 'E', 5),
(101, 5, 'A', 1),
(106, 5, 'A', 2),
(111, 5, 'A', 3),
(116, 5, 'A', 4),
(121, 5, 'A', 5),
(102, 5, 'B', 1),
(107, 5, 'B', 2),
(112, 5, 'B', 3),
(117, 5, 'B', 4),
(122, 5, 'B', 5),
(103, 5, 'C', 1),
(108, 5, 'C', 2),
(113, 5, 'C', 3),
(118, 5, 'C', 4),
(123, 5, 'C', 5),
(104, 5, 'D', 1),
(109, 5, 'D', 2),
(114, 5, 'D', 3),
(119, 5, 'D', 4),
(124, 5, 'D', 5),
(105, 5, 'E', 1),
(110, 5, 'E', 2),
(115, 5, 'E', 3),
(120, 5, 'E', 4),
(125, 5, 'E', 5),
(126, 6, 'A', 1),
(131, 6, 'A', 2),
(136, 6, 'A', 3),
(141, 6, 'A', 4),
(146, 6, 'A', 5),
(127, 6, 'B', 1),
(132, 6, 'B', 2),
(137, 6, 'B', 3),
(142, 6, 'B', 4),
(147, 6, 'B', 5),
(128, 6, 'C', 1),
(133, 6, 'C', 2),
(138, 6, 'C', 3),
(143, 6, 'C', 4),
(148, 6, 'C', 5),
(129, 6, 'D', 1),
(134, 6, 'D', 2),
(139, 6, 'D', 3),
(144, 6, 'D', 4),
(149, 6, 'D', 5),
(130, 6, 'E', 1),
(135, 6, 'E', 2),
(140, 6, 'E', 3),
(145, 6, 'E', 4),
(150, 6, 'E', 5),
(151, 7, 'A', 1),
(156, 7, 'A', 2),
(161, 7, 'A', 3),
(166, 7, 'A', 4),
(171, 7, 'A', 5),
(152, 7, 'B', 1),
(157, 7, 'B', 2),
(162, 7, 'B', 3),
(167, 7, 'B', 4),
(172, 7, 'B', 5),
(153, 7, 'C', 1),
(158, 7, 'C', 2),
(163, 7, 'C', 3),
(168, 7, 'C', 4),
(173, 7, 'C', 5),
(154, 7, 'D', 1),
(159, 7, 'D', 2),
(164, 7, 'D', 3),
(169, 7, 'D', 4),
(174, 7, 'D', 5),
(155, 7, 'E', 1),
(160, 7, 'E', 2),
(165, 7, 'E', 3),
(170, 7, 'E', 4),
(175, 7, 'E', 5);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `entradas`
--

CREATE TABLE `entradas` (
  `id` int(11) NOT NULL,
  `reserva_id` int(11) NOT NULL,
  `funcion_id` int(11) NOT NULL,
  `butaca_id` int(11) NOT NULL,
  `estado` enum('reservada','pagada','cancelada','usada') NOT NULL DEFAULT 'reservada',
  `qr_codigo` varchar(64) DEFAULT NULL,
  `fecha_uso` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `funciones`
--

CREATE TABLE `funciones` (
  `id` int(11) NOT NULL,
  `sala_id` int(11) NOT NULL,
  `pelicula_id` int(11) NOT NULL,
  `fecha_hora` datetime NOT NULL,
  `precio` decimal(10,2) NOT NULL,
  `idioma` varchar(20) NOT NULL DEFAULT 'Espanol'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `generos`
--

CREATE TABLE `generos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `locales`
--

CREATE TABLE `locales` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `direccion` varchar(100) NOT NULL,
  `telefono` varchar(30) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `locales`
--

INSERT INTO `locales` (`id`, `nombre`, `direccion`, `telefono`) VALUES
(1, 'Cine Paradiso Unicenter', 'Parana 3745, San Isidro', '011 0912-2018'),
(2, 'Cine Paradiso Abasto', 'Av. Corrientes 3247, CABA', '011 1812-2022'),
(3, 'Cine Paradiso Caballito', 'Antezana 247, CABA', '011 1234-5678');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `peliculas`
--

CREATE TABLE `peliculas` (
  `id` int(11) NOT NULL,
  `imdb_id` varchar(50) NOT NULL,
  `titulo` varchar(200) NOT NULL,
  `sinopsis` text DEFAULT NULL,
  `duracion_min` int(11) NOT NULL,
  `clasificacion` varchar(100) DEFAULT NULL,
  `poster_url` varchar(500) DEFAULT NULL,
  `fecha_estreno` date DEFAULT NULL,
  `activa` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `pelicula_genero`
--

CREATE TABLE `pelicula_genero` (
  `pelicula_id` int(11) NOT NULL,
  `genero_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `reservas`
--

CREATE TABLE `reservas` (
  `id` int(11) NOT NULL,
  `usuario_id` int(11) NOT NULL,
  `funcion_id` int(11) NOT NULL,
  `total` decimal(10,2) NOT NULL,
  `estado` enum('pendiente','confirmada','cancelada') NOT NULL DEFAULT 'pendiente',
  `fecha_reserva` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `reserva_servicios`
--

CREATE TABLE `reserva_servicios` (
  `id` int(11) NOT NULL,
  `reserva_id` int(11) NOT NULL,
  `servicio_id` int(11) NOT NULL,
  `cantidad` int(11) NOT NULL DEFAULT 1,
  `subtotal` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `salas`
--

CREATE TABLE `salas` (
  `id` int(11) NOT NULL,
  `local_id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `salas`
--

INSERT INTO `salas` (`id`, `local_id`, `nombre`) VALUES
(1, 1, 'Sala 1'),
(2, 1, 'Sala 2'),
(3, 1, 'Sala 3'),
(4, 2, 'Sala 1'),
(5, 2, 'Sala 2'),
(6, 3, 'Sala 1'),
(7, 3, 'Sala 2');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `servicios`
--

CREATE TABLE `servicios` (
  `id` int(11) NOT NULL,
  `nombre` varchar(200) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `precio` decimal(10,2) NOT NULL,
  `tipo` enum('comida','bebida','estacionamiento','vip','otro') NOT NULL DEFAULT 'otro',
  `disponible` tinyint(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `servicios`
--

INSERT INTO `servicios` (`id`, `nombre`, `descripcion`, `precio`, `tipo`, `disponible`) VALUES
(1, 'Combo Pochoclo Grande + 2 Gaseosas', 'Balde gigante de pochoclo y dos vasos de 500ml', 10000.00, 'comida', 1),
(2, 'Nachos con Queso', 'Porcion de nachos crujientes con dip de queso cheddar caliente', 8000.00, 'comida', 1),
(3, 'Estacionamiento por Funcion', 'Estacionamiento cubierto exclusivo dentro del complejo', 2000.00, 'estacionamiento', 1),
(4, 'Acceso VIP Sala Lounge', 'Acceso a la sala de espera preferencial con bebidas de cortesia', 15000.00, 'vip', 1),
(5, 'Agua Mineral 500ml', 'Botella de agua mineral sin gas', 1500.00, 'bebida', 1);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `nombre_completo` varchar(100) NOT NULL,
  `email` varchar(200) NOT NULL,
  `clave` varchar(200) NOT NULL,
  `rol` enum('cliente','admin') NOT NULL DEFAULT 'cliente',
  `token_verificacion` varchar(255) DEFAULT NULL,
  `cuenta_confirmada` tinyint(1) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `butacas`
--
ALTER TABLE `butacas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `sala_id` (`sala_id`,`fila`,`numero`);

--
-- Indices de la tabla `entradas`
--
ALTER TABLE `entradas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `funcion_id` (`funcion_id`,`butaca_id`),
  ADD UNIQUE KEY `qr_codigo` (`qr_codigo`),
  ADD KEY `reserva_id` (`reserva_id`),
  ADD KEY `butaca_id` (`butaca_id`);

--
-- Indices de la tabla `funciones`
--
ALTER TABLE `funciones`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `sala_id` (`sala_id`,`fecha_hora`),
  ADD KEY `pelicula_id` (`pelicula_id`);

--
-- Indices de la tabla `generos`
--
ALTER TABLE `generos`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indices de la tabla `locales`
--
ALTER TABLE `locales`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`),
  ADD UNIQUE KEY `direccion` (`direccion`);

--
-- Indices de la tabla `peliculas`
--
ALTER TABLE `peliculas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `imdb_id` (`imdb_id`);

--
-- Indices de la tabla `pelicula_genero`
--
ALTER TABLE `pelicula_genero`
  ADD PRIMARY KEY (`pelicula_id`,`genero_id`),
  ADD KEY `genero_id` (`genero_id`);

--
-- Indices de la tabla `reservas`
--
ALTER TABLE `reservas`
  ADD PRIMARY KEY (`id`),
  ADD KEY `usuario_id` (`usuario_id`),
  ADD KEY `funcion_id` (`funcion_id`);

--
-- Indices de la tabla `reserva_servicios`
--
ALTER TABLE `reserva_servicios`
  ADD PRIMARY KEY (`id`),
  ADD KEY `reserva_id` (`reserva_id`),
  ADD KEY `servicio_id` (`servicio_id`);

--
-- Indices de la tabla `salas`
--
ALTER TABLE `salas`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `local_id` (`local_id`,`nombre`);

--
-- Indices de la tabla `servicios`
--
ALTER TABLE `servicios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nombre` (`nombre`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `butacas`
--
ALTER TABLE `butacas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=256;

--
-- AUTO_INCREMENT de la tabla `entradas`
--
ALTER TABLE `entradas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `funciones`
--
ALTER TABLE `funciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `generos`
--
ALTER TABLE `generos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `locales`
--
ALTER TABLE `locales`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT de la tabla `peliculas`
--
ALTER TABLE `peliculas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `reservas`
--
ALTER TABLE `reservas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `reserva_servicios`
--
ALTER TABLE `reserva_servicios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT de la tabla `salas`
--
ALTER TABLE `salas`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT de la tabla `servicios`
--
ALTER TABLE `servicios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `butacas`
--
ALTER TABLE `butacas`
  ADD CONSTRAINT `butacas_ibfk_1` FOREIGN KEY (`sala_id`) REFERENCES `salas` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `entradas`
--
ALTER TABLE `entradas`
  ADD CONSTRAINT `entradas_ibfk_1` FOREIGN KEY (`reserva_id`) REFERENCES `reservas` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `entradas_ibfk_2` FOREIGN KEY (`funcion_id`) REFERENCES `funciones` (`id`),
  ADD CONSTRAINT `entradas_ibfk_3` FOREIGN KEY (`butaca_id`) REFERENCES `butacas` (`id`);

--
-- Filtros para la tabla `funciones`
--
ALTER TABLE `funciones`
  ADD CONSTRAINT `funciones_ibfk_1` FOREIGN KEY (`sala_id`) REFERENCES `salas` (`id`),
  ADD CONSTRAINT `funciones_ibfk_2` FOREIGN KEY (`pelicula_id`) REFERENCES `peliculas` (`id`);

--
-- Filtros para la tabla `pelicula_genero`
--
ALTER TABLE `pelicula_genero`
  ADD CONSTRAINT `pelicula_genero_ibfk_1` FOREIGN KEY (`pelicula_id`) REFERENCES `peliculas` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `pelicula_genero_ibfk_2` FOREIGN KEY (`genero_id`) REFERENCES `generos` (`id`) ON DELETE CASCADE;

--
-- Filtros para la tabla `reservas`
--
ALTER TABLE `reservas`
  ADD CONSTRAINT `reservas_ibfk_1` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`),
  ADD CONSTRAINT `reservas_ibfk_2` FOREIGN KEY (`funcion_id`) REFERENCES `funciones` (`id`);

--
-- Filtros para la tabla `reserva_servicios`
--
ALTER TABLE `reserva_servicios`
  ADD CONSTRAINT `reserva_servicios_ibfk_1` FOREIGN KEY (`reserva_id`) REFERENCES `reservas` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `reserva_servicios_ibfk_2` FOREIGN KEY (`servicio_id`) REFERENCES `servicios` (`id`);

--
-- Filtros para la tabla `salas`
--
ALTER TABLE `salas`
  ADD CONSTRAINT `salas_ibfk_1` FOREIGN KEY (`local_id`) REFERENCES `locales` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
