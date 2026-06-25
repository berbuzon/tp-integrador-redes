import socket          # Permite crear la comunicación TCP entre cliente y servidor.
import threading       # Permite atender varios clientes al mismo tiempo mediante hilos.

from datetime import datetime  # Se utiliza para implementar el comando /hora.

from conexion import conectar_db  # Función que abre la conexión con la base de datos MySQL.
from server_api import guardar_repositorios, guardar_followers  # Funciones que consultan la API de GitHub y guardan datos.


# Lista donde el servidor mantiene los clientes actualmente conectados.
clientes_conectados = []


def iniciar_servidor():
    # Dirección IP y puerto donde escuchará el servidor.
    host = "127.0.0.1"
    port = 12345

    # Crea el socket TCP del servidor.
    # AF_INET indica que se usará IPv4.
    # SOCK_STREAM indica que se usará TCP.
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Asocia el socket a una IP y a un puerto.
    # Si el puerto ya está ocupado, muestra un mensaje y no inicia otro servidor.
    try:
        servidor.bind((host, port))
    except OSError:
        print(f"El puerto {port} ya está en uso.")
        return

    # El servidor comienza a escuchar conexiones entrantes.
    # El número 5 indica cuántas conexiones pueden quedar en cola de espera
    # hasta que el servidor las acepte con accept().
    servidor.listen(5)

    # Evita que accept() quede bloqueado indefinidamente.
    # Esto permite detener el servidor con Ctrl + C.
    servidor.settimeout(1)

    print("======================================")
    print("        SERVIDOR INICIADO")
    print(f"Escuchando en {host}:{port}")
    print("======================================")

    # Hilo adicional que permite escribir desde la consola del servidor
    # y enviar mensajes a clientes conectados.
    hilo_consola = threading.Thread(target=consola_servidor)
    hilo_consola.daemon = True #Si termina el programa principal, este hilo también debe terminar automáticamente
    hilo_consola.start()

    try:
        while True:
            try:
                # Espera la conexión de un cliente.
                cliente, direccion = servidor.accept()

                # Crea un hilo para atender a ese cliente.
                # Así el servidor puede seguir aceptando otros clientes.
                hilo = threading.Thread(
                    target=manejar_cliente,
                    args=(cliente, direccion)
                )

                # Inicia el hilo del cliente.
                hilo.start()

            except socket.timeout:
                continue

    except KeyboardInterrupt:
        print("\nServidor detenido.")

    finally:
        # Cierra el socket principal del servidor.
        servidor.close()


def manejar_cliente(cliente, direccion):
    # Esta función se ejecuta en un hilo independiente por cada cliente conectado.
    print(f"[SERVIDOR] Cliente conectado: {direccion}")

    try:
        # Pide el nombre de usuario al cliente.
        cliente.send("Usuario: ".encode("utf-8"))
        username = cliente.recv(1024).decode("utf-8").strip()

        # Pide la contraseña al cliente.
        cliente.send("Contraseña: ".encode("utf-8"))
        password = cliente.recv(1024).decode("utf-8").strip()

        # Valida usuario y contraseña contra la base de datos.
        if not validar_usuario(username, password):
            cliente.send("[Server] Usuario o contraseña incorrectos. Cerrando sesión.\n".encode("utf-8"))
            cliente.close()
            return

        # Si el login es correcto, guarda el cliente en la lista de conectados.
        clientes_conectados.append({
            "cliente": cliente,
            "username": username
        })

        # Envía mensaje de bienvenida.
        cliente.send(f"[Server] Bienvenido {username}.\n".encode("utf-8"))

        # Bucle principal de comunicación con el cliente.
        while True:
            mensaje = cliente.recv(1024).decode("utf-8")

            if not mensaje:
                break

            mensaje = mensaje.strip()

            # Si el mensaje empieza con /, se interpreta como comando.
            if mensaje.startswith("/"):
                continuar = manejar_comando(mensaje, cliente, username)

                if not continuar:
                    break

            # Si no empieza con /, se toma como mensaje común de chat.
            else:
                print(f"{username}: {mensaje}")
                cliente.send(f"[Server] Mensaje recibido: {mensaje}\n".encode("utf-8"))

    except ConnectionResetError:
        print(f"[SERVIDOR] Cliente desconectado: {direccion}")

    finally:
        # Al salir, elimina al cliente de la lista de conectados.
        for item in clientes_conectados:
            if item["cliente"] == cliente:
                clientes_conectados.remove(item)
                break

        # Cierra el socket del cliente.
        cliente.close()
        print(f"[SERVIDOR] Conexión cerrada con {direccion}")


def validar_usuario(username, password):
    # Abre una conexión con la base de datos MySQL.
    db = conectar_db()

    # Crea un cursor para poder ejecutar consultas SQL.
    cursor = db.cursor()

    # Busca un usuario que coincida con el nombre y la contraseña recibidos.
    cursor.execute(
        "SELECT * FROM usuarios WHERE username = %s AND password = %s",
        (username, password)
    )

    # fetchone() devuelve un registro si encontró coincidencia.
    # Si no encuentra nada, devuelve None.
    usuario = cursor.fetchone()

    # Cierra el cursor y la conexión.
    cursor.close()
    db.close()

    # Devuelve True si encontró usuario, False si no encontró.
    return usuario is not None


def manejar_comando(mensaje, cliente, username):
    # Separa el comando del resto del mensaje.
    # Ejemplo: "/repos berbuzon" queda dividido en "/repos" y "berbuzon".
    partes = mensaje.split(" ", 1)
    comando = partes[0].lower()

    if comando == "/hora":
        # Devuelve la hora actual del servidor.
        hora = datetime.now().strftime("%H:%M:%S")
        cliente.send(f"[Server] Hora actual: {hora}\n".encode("utf-8"))

    elif comando == "/usuarios":
        # Arma una lista con los nombres de usuarios conectados.
        usuarios = [item["username"] for item in clientes_conectados]
        cliente.send(f"[Server] Usuarios conectados: {', '.join(usuarios)}\n".encode("utf-8"))

    elif comando == "/todos":
        # Envía un mensaje a todos los clientes conectados menos al que lo envió.
        if len(partes) < 2:
            cliente.send("[Server] Uso correcto: /todos mensaje\n".encode("utf-8"))
        else:
            texto = partes[1]
            enviar_a_todos(f"[Todos] {username}: {texto}\n", cliente)
            cliente.send("[Server] Mensaje enviado a todos.\n".encode("utf-8"))

    elif comando == "/repos":
        # Consulta los repositorios de un usuario de GitHub y los guarda en la base.
        if len(partes) < 2:
            cliente.send("[Server] Uso correcto: /repos usuario_github\n".encode("utf-8"))
        else:
            usuario_git = partes[1].strip()

            db = conectar_db()
            cursor = db.cursor()

            guardar_repositorios(usuario_git, cursor, db, cliente)

            cursor.close()
            db.close()

    elif comando == "/followers":
        # Consulta los followers de un usuario de GitHub y los guarda en la base.
        if len(partes) < 2:
            cliente.send("[Server] Uso correcto: /followers usuario_github\n".encode("utf-8"))
        else:
            usuario_git = partes[1].strip()

            db = conectar_db()
            cursor = db.cursor()

            guardar_followers(usuario_git, cursor, db, cliente)

            cursor.close()
            db.close()

    elif comando == "/adios":
        # Envía mensaje de despedida y corta la conexión con ese cliente.
        cliente.send("[Server] Hasta luego.\n".encode("utf-8"))
        return False

    else:
        # Si el comando no existe, informa al cliente.
        cliente.send("[Server] Comando no reconocido.\n".encode("utf-8"))

    return True


def enviar_a_todos(mensaje, cliente_actual):
    # Recorre la lista de todos los clientes conectados.
    for item in clientes_conectados:

        # Obtiene el socket del cliente.
        cliente = item["cliente"]

        # Evita enviar el mensaje al cliente que lo originó.
        if cliente != cliente_actual:
            try:
                cliente.send(mensaje.encode("utf-8"))
            except:
                # Si un cliente se desconectó, evita que falle el servidor.
                pass


def consola_servidor():
    # Permite escribir desde la terminal del servidor.
    # Formato esperado: @usuario mensaje
    while True:
        texto = input()

        if texto.startswith("@"):
            partes = texto.split(" ", 1)

            if len(partes) < 2:
                print("[SERVIDOR] Uso correcto: @usuario mensaje")
                continue

            usuario_destino = partes[0][1:]
            mensaje = partes[1]

            enviado = False

            # Busca el usuario conectado y le envía el mensaje.
            for item in clientes_conectados:
                if item["username"] == usuario_destino:
                    item["cliente"].send(f"[Servidor]: {mensaje}\n".encode("utf-8"))
                    enviado = True
                    break

            if enviado:
                print(f"[SERVIDOR] Mensaje enviado a {usuario_destino}")
            else:
                print(f"[SERVIDOR] Usuario {usuario_destino} no está conectado")


# Punto de entrada del programa.
iniciar_servidor()