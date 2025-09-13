from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "clave_secreta_super_segura"
app.config['UPLOAD_FOLDER'] = os.path.join("static", "uploads")

# =========================
# BASE DE DATOS
# =========================
def get_db_connection():
    conn = sqlite3.connect("productos.db")
    conn.row_factory = sqlite3.Row  # 👉 permite acceder por nombre, no por índice
    return conn

# Crear tabla si no existe
with get_db_connection() as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            precio REAL NOT NULL,
            imagen TEXT NOT NULL
        )
    """)
    conn.commit()

# =========================
# RUTAS
# =========================

# Página principal (clientes)
@app.route("/")
def index():
    conn = get_db_connection()
    productos = conn.execute("SELECT * FROM productos").fetchall()
    conn.close()
    return render_template("index.html", productos=productos)

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        password = request.form["password"]
        if usuario == "hosanna" and password == "18.2025":
            session["admin"] = True
            return redirect(url_for("admin"))
        else:
            flash("Usuario o contraseña incorrectos")
    return render_template("login.html")

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

# Panel de administración
@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect(url_for("login"))
    conn = get_db_connection()
    productos = conn.execute("SELECT * FROM productos").fetchall()
    conn.close()
    return render_template("admin.html", productos=productos)

# Subir producto
@app.route("/add", methods=["POST"])
def add():
    if not session.get("admin"):
        return redirect(url_for("login"))

    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
    imagen = request.files["imagen"]

    if imagen:
        filename = imagen.filename
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        imagen.save(filepath)

        conn = get_db_connection()
        conn.execute("INSERT INTO productos (nombre, descripcion, precio, imagen) VALUES (?, ?, ?, ?)",
                     (nombre, descripcion, precio, filename))
        conn.commit()
        conn.close()

    return redirect(url_for("admin"))

# Eliminar producto
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    if not session.get("admin"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    producto = conn.execute("SELECT * FROM productos WHERE id = ?", (id,)).fetchone()
    if producto:
        # eliminar la imagen del disco
        img_path = os.path.join(app.config["UPLOAD_FOLDER"], producto["imagen"])
        if os.path.exists(img_path):
            os.remove(img_path)
        conn.execute("DELETE FROM productos WHERE id = ?", (id,))
        conn.commit()
    conn.close()
    return redirect(url_for("admin"))

# =========================
# MAIN
# =========================
if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    app.run(host="0.0.0.0", port=8000, debug=True)
