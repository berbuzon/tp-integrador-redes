import pymysql  # Librería que permite conectarse a una base de datos MySQL desde Python.


# Crea y devuelve una conexión con la base de datos MySQL.
def conectar_db():

    conexion = pymysql.connect(

        # Servidor donde se encuentra la base de datos.
        host="localhost",

        # Puerto utilizado por MySQL.
        port=3307,

        # Usuario de la base de datos.
        user="root",

        # Contraseña del usuario.
        password="",

        # Nombre de la base de datos a utilizar.
        database="sockets",

        # Devuelve los resultados de las consultas como diccionarios,
        # utilizando el nombre de cada columna como clave.
        # No es necesario en este caso porque solo verifico si la consulta devolvió un registro o no, pero puede ser útil para futuras consultas.
        cursorclass=pymysql.cursors.DictCursor
    )

    # Devuelve el objeto conexión para que otras funciones puedan utilizarlo.
    return conexion