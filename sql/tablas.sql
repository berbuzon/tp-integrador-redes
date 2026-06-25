CREATE DATABASE IF NOT EXISTS sockets;

USE sockets;

CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS repositorios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(100) NOT NULL,
    repo_nombre VARCHAR(200) NOT NULL,
    repo_url VARCHAR(255) NOT NULL,
    fecha_creacion DATETIME
);

CREATE TABLE IF NOT EXISTS followers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(100) NOT NULL,
    seguidor VARCHAR(100) NOT NULL,
    tipo VARCHAR(50),
    html_url VARCHAR(255)
);

INSERT INTO usuarios (username, password)
VALUES 
('bernardo', '1234'),
('admin', 'admin');