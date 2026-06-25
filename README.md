# TP Integrador - Redes

## Descripción

Este proyecto consiste en el desarrollo de un sistema Cliente-Servidor utilizando sockets TCP en Python.

El servidor permite la conexión simultánea de múltiples clientes mediante hilos (threads), autenticando a los usuarios contra una base de datos MySQL.

Además, el servidor consume la API pública de GitHub para obtener información de repositorios y seguidores de un usuario, almacenando esos datos en la base de datos.

---

# Tecnologías utilizadas

* Python 3
* Socket TCP
* Threading
* PyMySQL
* Requests
* MySQL (XAMPP)
* GitHub REST API

---

# Estructura del proyecto

```
Tp_Integrador/

│
├── client.py
├── server.py
├── server_api.py
├── conexion.py
├── test_db.py
├── requirements.txt
└── README.md
```

---

# Requisitos

* Python 3.x
* MySQL
* XAMPP (o cualquier servidor MySQL)
* Base de datos "sockets"

---

# Instalación

Crear un entorno virtual:

```bash
python -m venv .venv
```

Activarlo:

Windows

```bash
.venv\Scripts\activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

---

# Base de datos

Crear una base de datos llamada:

```
sockets
```

Ejecutar el siguiente script SQL:

```sql
CREATE DATABASE IF NOT EXISTS sockets;

USE sockets;

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE repositorios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(100),
    repo_nombre VARCHAR(200),
    repo_url VARCHAR(255),
    fecha_creacion DATETIME
);

CREATE TABLE followers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(100),
    seguidor VARCHAR(100),
    tipo VARCHAR(50),
    html_url VARCHAR(255)
);

INSERT INTO usuarios(username,password)
VALUES
('bernardo','1234'),
('admin','admin');
```

Modificar en `conexion.py` los datos correspondientes al servidor MySQL si fuera necesario.

En este proyecto se utilizó MySQL en el puerto `3307`:

```python
host="localhost"
port=3307
user="root"
password=""
database="sockets"

---

# Ejecución

## Iniciar el servidor

```bash
python server.py
```

---

## Iniciar un cliente

Abrir otra terminal y ejecutar:

```bash
python client.py
```

Pueden abrirse varios clientes al mismo tiempo.

---

# Comandos disponibles

## Cliente

```
/hora
```

Obtiene la hora actual del servidor.

```
/usuarios
```

Muestra los usuarios actualmente conectados.

```
/todos mensaje
```

Envía un mensaje a todos los clientes conectados.

```
/repos usuario_github
```

Consulta los repositorios públicos de un usuario de GitHub y los almacena en la base de datos.

Ejemplo:

```
/repos berbuzon
```

---

```
/followers usuario_github
```

Consulta los seguidores públicos de un usuario de GitHub y los almacena en la base de datos.

Ejemplo:

```
/followers berbuzon
```

---

```
/adios
```

Finaliza la conexión con el servidor.

---

## Servidor

Desde la consola del servidor es posible enviar mensajes privados a un cliente conectado mediante el siguiente formato:

```
@usuario mensaje
```

Ejemplo:

```
@bernardo Hola Bernardo
```

---

# Funcionalidades implementadas

* Comunicación Cliente-Servidor mediante TCP.
* Atención simultánea de múltiples clientes utilizando hilos.
* Autenticación de usuarios contra MySQL.
* Consulta de la API REST de GitHub.
* Almacenamiento de repositorios y seguidores.
* Chat entre clientes.
* Envío de mensajes desde el servidor a un cliente.

---

# Autor

Bernardo Eliezer
