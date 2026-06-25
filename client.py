import socket      # Permite crear la conexión TCP con el servidor.
import threading   # Permite recibir mensajes sin bloquear el envío.

# Escucha continuamente los mensajes enviados por el servidor
# y los muestra en pantalla.
# Recibe el socket del cliente para poder leer los mensajes enviados por el servidor.
def recibir_mensajes(cliente):
    # Permanece escuchando mensajes mientras exista conexión con el servidor.
    while True:
        try:
            # Espera un mensaje del servidor.
            # recv() recibe los datos como bytes y decode() los convierte a texto.
            mensaje = cliente.recv(1024).decode("utf-8")

            # Si no se recibió ningún dato, significa que el servidor cerró la conexión.
            if not mensaje:
                break

            print(mensaje)
        # Si ocurre un error de comunicación, finaliza el hilo.
        except:
            break

# Crea el cliente, establece la conexión con el servidor
# y permite enviar y recibir mensajes.

# Dirección IP y puerto del servidor al que se conectará el cliente.
def iniciar_cliente():
    host = "127.0.0.1"
    port = 12345

    # Crea un socket TCP utilizando IPv4.
    
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Establece la conexión con el servidor.
        # El cliente inicia la conexión TCP con la dirección IP y el puerto del servidor.
        cliente.connect((host, port))
        print("==============================")
        print("      CLIENTE CONECTADO")
        print("==============================")

        # Crea un hilo encargado de recibir los mensajes enviados por el servidor.
        hilo_recibir = threading.Thread(
            target=recibir_mensajes,
            args=(cliente,)
        )
        # El hilo finalizará automáticamente cuando termine el programa principal.
        hilo_recibir.daemon = True
        # Inicia el hilo que queda escuchando mensajes del servidor.
        hilo_recibir.start()

        # Permite al usuario escribir mensajes continuamente.
        while True:
            # Lee el mensaje escrito por el usuario.
            mensaje = input("> ")
            # Convierte el mensaje a bytes y lo envía al servidor.
            cliente.send(mensaje.encode("utf-8"))
            # Si el usuario escribe /adios, finaliza el cliente.
            if mensaje.strip().lower() == "/adios":
                break
    # Se ejecuta si el servidor no está disponible.
    except ConnectionRefusedError:
        print("No se pudo conectar al servidor.")
        
    # Cierra el socket del cliente y libera la conexión.
    finally:
        cliente.close()
        print("Conexión cerrada.")


iniciar_cliente()