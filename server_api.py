import requests  # Permite realizar solicitudes HTTP a la API de GitHub.

# Consulta la API de GitHub para obtener los repositorios públicos
# de un usuario y los guarda en la base de datos.

# Recibe el nombre del usuario de GitHub, el cursor y la conexión a la base de datos, y el socket del cliente para poder enviar la respuesta.
def guardar_repositorios(usuario_git, cursor, db, cliente):

# Muestra en la consola del servidor el usuario recibido.
# Se utilizó para verificar que el nombre llegaba correctamente.

    # print(f"Usuario recibido: '{usuario_git}'")
    
# Construye dinámicamente la URL de la API de GitHub
# utilizando el usuario recibido.

    url = f"https://api.github.com/users/{usuario_git}/repos"
    
# Muestra la URL que será consultada.

    # print(f"URL consultada: {url}")

# Parámetros enviados a la API.
# Ordena los repositorios por fecha de creación descendente.

    parametros = {
        "sort": "created",
        "direction": "desc"
    }

# Realiza una solicitud HTTP GET a la API de GitHub.
# Devuelve un objeto Response, que contiene el código HTTP y, si la solicitud fue exitosa, los datos devueltos por la API.

    respuesta = requests.get(url, params=parametros)
    
# Verifica que la API respondió correctamente (HTTP 200 OK).

    if respuesta.status_code == 200:
        # Convierte la respuesta JSON de la API en una lista de diccionarios de Python.
        repositorios = respuesta.json()
        
        # Elimina los repositorios previamente guardados para evitar duplicados.
        cursor.execute(
            "DELETE FROM repositorios WHERE usuario = %s",
            (usuario_git,)
        )
        db.commit()

# Recorre cada repositorio recibido desde la API.
        for repo in repositorios:
            # Extrae los datos que serán almacenados en la base de datos.
            datos = (
                usuario_git,
                repo["name"],
                repo["html_url"],
                repo["created_at"]
            )
            # Inserta un repositorio en la tabla repositorios. (# marcadores de posición %s son reemplazados por los valores de la tupla datos)
            cursor.execute(
                """
                INSERT INTO repositorios
                (usuario, repo_nombre, repo_url, fecha_creacion)
                VALUES (%s, %s, %s, %s) 
                """,
                datos
            )
        # Guarda definitivamente los cambios en la base de datos.
        db.commit()
        
        # Informa al cliente que los repositorios fueron almacenados correctamente.
        cliente.send(f"[Server] Repositorios de {usuario_git} guardados correctamente.\n".encode("utf-8"))
    # Si la API devuelve un error (por ejemplo 404),
    # informa el código al cliente.
    else:
        cliente.send(f"[Server] Error al consultar repositorios. Código: {respuesta.status_code}\n".encode("utf-8"))

# Consulta la API de GitHub para obtener los seguidores de un usuario
# y los guarda en la base de datos.
def guardar_followers(usuario_git, cursor, db, cliente):
    url = f"https://api.github.com/users/{usuario_git}/followers"

    respuesta = requests.get(url)

    if respuesta.status_code == 200:
        followers = respuesta.json()
        
        cursor.execute(
            "DELETE FROM followers WHERE usuario = %s",
            (usuario_git,)
        )
        db.commit()

        for follower in followers:
            datos = (
                usuario_git,
                follower["login"],
                follower["type"],
                follower["html_url"]
            )

            cursor.execute(
                """
                INSERT INTO followers
                (usuario, seguidor, tipo, html_url)
                VALUES (%s, %s, %s, %s)
                """,
                datos
            )

        db.commit()
        cliente.send(f"[Server] Followers de {usuario_git} guardados correctamente.\n".encode("utf-8"))
    else:
        cliente.send(f"[Server] Error al consultar followers. Código: {respuesta.status_code}\n".encode("utf-8"))