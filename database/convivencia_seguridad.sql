-- SICSC - Sistema de Indicadores de Convivencia y Seguridad Ciudadana
-- Fuente de datos: DANE, Encuesta de Convivencia y Seguridad Ciudadana (ECSC) 2024
-- Ejecutar completo en MySQL Workbench antes de correr main.py

CREATE DATABASE IF NOT EXISTS convivencia_seguridad
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE convivencia_seguridad;

-- Territorio (abstracto) se guarda en una sola tabla con columna "tipo"
CREATE TABLE IF NOT EXISTS territorios (
  codigo       VARCHAR(10)  PRIMARY KEY,
  nombre       VARCHAR(120) NOT NULL,
  tipo         ENUM('ciudad', 'zona') NOT NULL,
  departamento VARCHAR(80)  NULL,   -- solo ciudades
  ambito       VARCHAR(20)  NULL    -- solo zonas
);

CREATE TABLE IF NOT EXISTS instituciones (
  codigo VARCHAR(20)  PRIMARY KEY,
  nombre VARCHAR(150) NOT NULL
);

-- Asociación: una institución atiende muchos delitos (puede quedar en NULL)
CREATE TABLE IF NOT EXISTS delitos (
  codigo         VARCHAR(20)  PRIMARY KEY,
  nombre         VARCHAR(120) NOT NULL,
  unidad         ENUM('personas', 'hogares') NOT NULL,
  cuadro         INT NOT NULL,
  institucion_id VARCHAR(20)  NULL,
  FOREIGN KEY (institucion_id) REFERENCES instituciones(codigo) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS encuestas (
  codigo           VARCHAR(20)  PRIMARY KEY,
  nombre           VARCHAR(150) NOT NULL,
  anio_referencia  INT NOT NULL,
  anio_publicacion INT NOT NULL
);

-- Muchos a muchos Territorio <-> Delito
CREATE TABLE IF NOT EXISTS mediciones (
  id                INT AUTO_INCREMENT PRIMARY KEY,
  territorio_codigo VARCHAR(10) NOT NULL,
  delito_codigo     VARCHAR(20) NOT NULL,
  encuesta_codigo   VARCHAR(20) NOT NULL,
  FOREIGN KEY (territorio_codigo) REFERENCES territorios(codigo) ON DELETE CASCADE,
  FOREIGN KEY (delito_codigo)     REFERENCES delitos(codigo)     ON DELETE CASCADE,
  FOREIGN KEY (encuesta_codigo)   REFERENCES encuestas(codigo),
  UNIQUE KEY uq_medicion (territorio_codigo, delito_codigo, encuesta_codigo)
);

-- Composición: si se borra la medición, se borran sus resultados
CREATE TABLE IF NOT EXISTS resultados (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  medicion_id  INT NOT NULL,
  categoria    VARCHAR(20)   NOT NULL,
  total_miles  DECIMAL(12,3) NOT NULL,
  porcentaje   DECIMAL(6,3)  NOT NULL,
  cve          DECIMAL(7,3)  NOT NULL,
  CONSTRAINT chk_porcentaje CHECK (porcentaje >= 0 AND porcentaje <= 100),
  CONSTRAINT chk_total CHECK (total_miles >= 0),
  FOREIGN KEY (medicion_id) REFERENCES mediciones(id) ON DELETE CASCADE,
  UNIQUE KEY uq_resultado (medicion_id, categoria)
);
