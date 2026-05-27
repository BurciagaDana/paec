import sqlite3

DB_NAME = "paec_users.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            password TEXT,
            nombre TEXT DEFAULT 'Sin nombre',
            bio TEXT DEFAULT 'Hola, soy nuev@ en PAEC.'
        )
    """)
    conn.commit()
    conn.close()

def registrar_usuario(username, email, password):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO usuarios (username, email, password) VALUES (?, ?, ?)", (username, email, password))
        conn.commit()
        conn.close()
        return True, f"Cuenta creada con éxito para: {username}"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Error: El usuario o el correo ya existen."

def verificar_usuario(credencial, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM usuarios WHERE (username=? OR email=?) AND password=?", (credencial, credencial, password))
    resultado = cursor.fetchone()
    conn.close()
    return resultado[0] if resultado else None

def obtener_datos_usuario(username):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT nombre, bio FROM usuarios WHERE username=?", (username,))
    data = cursor.fetchone()
    conn.close()
    return data if data else ("Sin nombre", "Hola, soy nuev@ en PAEC.")

def actualizar_perfil_db(username, nombre, bio):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET nombre=?, bio=? WHERE username=?", (nombre, bio, username))
    conn.commit()
    conn.close()


def imprimir_base_datos():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios")
    registros = cursor.fetchall()
    conn.close()
    
    print("\n--- REGISTRO DE USUARIOS EN BD ---")
    if not registros:
        print("La base de datos está vacía.")
    else:
        for u in registros:
            print(f"ID: {u[0]} | Usuario: {u[1]} | Email: {u[2]} | Nombre: {u[4]}")
    print("-----------------------------------\n")