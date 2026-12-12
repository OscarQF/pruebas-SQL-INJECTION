
import os
import secrets
import mysql.connector

from flask import (
    Flask, render_template, request,
    redirect, url_for, session
)

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)


# 1. Conexion con la base de datos
def get_connection(editor=False):
    if editor:
        usuario = "app_editor"
        password = "editor_lab"
    else:
        usuario = os.getenv("DB_USER", "app_user")
        password = os.getenv("DB_PASSWORD", "app_lab")

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=usuario,
        password=password,
        database=os.getenv("DB_NAME", "gamestore")
    )


# 2. Ejecucion de consultas SQL
def ejecutar_consulta(sql, parametros=None):
    conexion = get_connection()
    cursor = conexion.cursor(dictionary=True)

    try:
        cursor.execute(sql, parametros)
        resultados = cursor.fetchall()
        return resultados
    finally:
        cursor.close()
        conexion.close()

def ejecutar_escritura(sql, parametros, editor=False):
    conexion = get_connection(editor)
    cursor = conexion.cursor()

    try:
        cursor.execute(sql, parametros)
        filas_afectadas = cursor.rowcount
        conexion.commit()
        return filas_afectadas

    except mysql.connector.Error:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


# 3. Comprobar el modo de funcionamiento
def modo_seguro():
    return session.get("modo", "vulnerable") == "seguro"


# 4. Cambiar entre modo vulnerable y protegido
@app.route("/modo/<modo>")
def cambiar_modo(modo):
    if modo in ["vulnerable", "seguro"]:
        session["modo"] = modo
        session.pop("usuario", None)

    return redirect(url_for("index"))


# 5. Pagina principal y buscador
@app.route("/")
def index():
    busqueda = request.args.get("busqueda", "")
    error = None
    videojuegos = []
    parametros = None

    if modo_seguro():
        sql = "SELECT * FROM Videojuegos WHERE Titulo LIKE %s"
        parametros = ("%" + busqueda + "%",)
    else:
        sql = (
            "SELECT * FROM Videojuegos WHERE Titulo LIKE '%"
            + busqueda + "%'"
        )

    try:
        videojuegos = ejecutar_consulta(sql, parametros)
    except mysql.connector.Error:
        error = "No se ha podido ejecutar la consulta."

    return render_template(
        "index.html",
        videojuegos=videojuegos,
        busqueda=busqueda,
        sql=sql,
        parametros=parametros,
        error=error
    )


# 6. Inicio de sesion
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    sql = None
    parametros = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if modo_seguro():
            sql = (
                "SELECT UsuarioID, Username, Rol "
                "FROM Usuarios "
                "WHERE Username = %s AND Password = %s"
            )
            parametros = (username, password)
        else:
            sql = (
                "SELECT UsuarioID, Username, Rol "
                "FROM Usuarios WHERE Username = '"
                + username
                + "' AND Password = '"
                + password + "'"
            )

        try:
            usuarios = ejecutar_consulta(sql, parametros)

            if usuarios:
                session["usuario"] = usuarios[0]["Username"]

                return render_template(
                    "login.html",
                    exito=True,
                    sql=sql,
                    parametros=parametros
                )

            error = "Usuario o contraseña incorrectos."

        except mysql.connector.Error:
            error = "No se ha podido ejecutar la consulta."

    return render_template(
        "login.html",
        error=error,
        sql=sql,
        parametros=parametros
    )


# 7. Cerrar sesion
@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("index"))


# 8. Consultar detalles de un videojuego
@app.route("/videojuego")
def videojuego():
    identificador = request.args.get("id", "1")
    error = None
    resultados = []
    parametros = None

    if modo_seguro():
        sql = (
            "SELECT * FROM Videojuegos "
            "WHERE VideojuegoID = %s"
        )
        parametros = (identificador,)
    else:
        sql = (
            "SELECT * FROM Videojuegos "
            "WHERE VideojuegoID = " + identificador
        )

    try:
        resultados = ejecutar_consulta(sql, parametros)
    except mysql.connector.Error:
        error = "No se ha podido ejecutar la consulta."

    return render_template(
        "videojuego.html",
        videojuegos=resultados,
        sql=sql,
        parametros=parametros,
        error=error
    )

@app.route("/laboratorio", methods=["GET", "POST"])
def laboratorio():
    error = None
    mensaje = None
    sql = None
    parametros = None

    perfil = request.form.get("perfil", "lector")
    editor = perfil == "editor"

    if request.method == "POST":
        operacion = request.form.get("operacion")

        try:
            if operacion == "insertar":
                titulo = request.form.get("titulo", "")

                sql = (
                    "INSERT INTO Videojuegos_Pruebas "
                    "(Titulo, Plataforma, Precio) "
                    "VALUES (%s, %s, %s)"
                )

                parametros = (titulo, "PC", 10.00)

            elif operacion == "borrar":
                identificador = int(request.form.get("id", ""))

                sql = (
                    "DELETE FROM Videojuegos_Pruebas "
                    "WHERE VideojuegoID = %s"
                )

                parametros = (identificador,)

            if sql:
                filas = ejecutar_escritura(
                    sql, parametros, editor
                )

                mensaje = f"Filas afectadas: {filas}"

        except mysql.connector.Error as e:
            error = str(e)

        except ValueError:
            error = "El identificador debe ser numerico."

    videojuegos = ejecutar_consulta(
        "SELECT * FROM Videojuegos_Pruebas"
    )

    return render_template(
        "laboratorio.html",
        videojuegos=videojuegos,
        perfil=perfil,
        mensaje=mensaje,
        error=error,
        sql=sql,
        parametros=parametros
    )
# 9. Arrancar la aplicacion
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
