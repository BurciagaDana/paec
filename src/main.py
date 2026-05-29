import flet as ft
import os
import sqlite3
import platform
import subprocess
from config import *

usuario_actual = {"username": None}

def abrir_archivo_externo(ruta):
    ruta_absoluta = os.path.abspath(ruta)
    if os.path.exists(ruta_absoluta):
        if platform.system() == "Windows":
            os.startfile(ruta_absoluta)
        elif platform.system() == "Darwin":
            subprocess.call(["open", ruta_absoluta])
        else:
            subprocess.call(["xdg-open", ruta_absoluta])
    else:
        print(f"Error: {ruta_absoluta}")

def init_db():
    conn = sqlite3.connect("paec_users.db")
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
        conn = sqlite3.connect("paec_users.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO usuarios (username, email, password) VALUES (?, ?, ?)", (username, email, password))
        conn.commit()
        conn.close()
        return True, f"Cuenta creada: {username}"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Error: El usuario o el correo ya existen."

def verificar_usuario(credencial, password):
    conn = sqlite3.connect("paec_users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE (username=? OR email=?) AND password=?", (credencial, credencial, password))
    resultado = cursor.fetchone()
    conn.close()
    return resultado is not None

def obtener_datos_usuario(username):
    conn = sqlite3.connect("paec_users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT nombre, bio FROM usuarios WHERE username=?", (username,))
    data = cursor.fetchone()
    conn.close()
    return data if data else ("Sin nombre", "Hola, soy nuev@ en PAEC.")

def actualizar_perfil_db(username, nombre, bio):
    conn = sqlite3.connect("paec_users.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET nombre=?, bio=? WHERE username=?", (nombre, bio, username))
    conn.commit()
    conn.close()

def main(page: ft.Page):
    init_db()
    page.title = "★ PROYECTO PA3C ★"
    page.window.width = 950
    page.window.height = 750
    page.padding = 0
    page.spacing = 0
    page.bgcolor = BG_RESPALDO
    page.theme = ft.Theme(font_family="Courier New", visual_density=ft.VisualDensity.COMPACT)

    ruta_fondo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "wall.png")
    fondo_imagen = ft.Image(src="assets/wall.png", fit=ft.ImageFit.COVER, expand=True) if os.path.exists(ruta_fondo) else ft.Container(bgcolor=BG_RESPALDO, expand=True)
    contenedor_fondo = ft.Container(content=fondo_imagen, left=0, top=0, right=0, bottom=0)

    txt_user = ft.TextField(label="[ USUARIO / EMAIL ]", **ESTILO_INPUT)
    txt_email = ft.TextField(label="[ CORREO ELECTRONICO ]", visible=False, **ESTILO_INPUT)
    txt_pass = ft.TextField(label="[ CONTRASEÑA ]", password=True, can_reveal_password=True, **ESTILO_INPUT)
    
    def cambiar_modo(e):
        if modo_selector.value == "REGISTRO":
            txt_email.visible = True
            txt_user.label = "[ NUEVO USUARIO ]"
        else:
            txt_email.visible = False
            txt_user.label = "[ USUARIO / EMAIL ]"
        page.update()

    modo_selector = ft.Dropdown(value="LOGIN", options=[ft.dropdown.Option("LOGIN"), ft.dropdown.Option("REGISTRO")], width=260, height=45, bgcolor="#0D0D11", border_color=BORDE_PASTEL, color="white", border_radius=0, border_width=2, on_change=cambiar_modo)
    
    def cerrar_modal(e):
        capa_oscura_login.visible = False
        page.update()

    def procesar_accion(e):
        if not txt_user.value or not txt_pass.value:
            page.open(ft.SnackBar(ft.Text("Campos obligatorios vacíos.")))
            return
        if modo_selector.value == "REGISTRO":
            if not txt_email.value:
                page.open(ft.SnackBar(ft.Text("Falta el correo electrónico.")))
                return
            exito, mensaje = registrar_usuario(txt_user.value, txt_email.value, txt_pass.value)
            page.open(ft.SnackBar(ft.Text(mensaje)))
        else:
            if verificar_usuario(txt_user.value, txt_pass.value):
                usuario_actual["username"] = txt_user.value
                page.open(ft.SnackBar(ft.Text("¡Acceso concedido!")))
                cerrar_modal(None)
                cargar_menu()
            else:
                page.open(ft.SnackBar(ft.Text("Credenciales incorrectas.")))

    capa_oscura_login = ft.Container(content=ft.Container(padding=25, bgcolor="#14141A", border=ft.border.all(2, BORDE_PASTEL), width=310, content=ft.Column([ft.Text("⚡ [ ACCESO AL SISTEMA ] ⚡", size=13, weight="bold", color="#00FFFF"), ft.Divider(color=BORDE_PASTEL, height=5), modo_selector, txt_user, txt_email, txt_pass, ft.Row([ft.TextButton("EXECUTE_", on_click=procesar_accion, style=ft.ButtonStyle(color="#FF66B2")), ft.TextButton("CANCEL_", on_click=cerrar_modal, style=ft.ButtonStyle(color="white"))], alignment=ft.MainAxisAlignment.END, spacing=10)], spacing=12, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER)), alignment=ft.alignment.center, bgcolor="#F2000000", visible=False, expand=True)

    def abrir_modal_login(e):
        capa_oscura_login.visible = True
        page.update()

    def salir_sistema(e):
        usuario_actual["username"] = None
        pantalla_bienvenida()

    def aplicar_fondo_total(contenido_vista):
        botones = []
        if usuario_actual["username"]:
            botones.append(ft.Container(content=ft.Text("PERFIL", size=10, weight="bold", color="white"), padding=8, bgcolor="#333344", border=ft.border.all(1, "white"), on_click=abrir_perfil))
            botones.append(ft.Container(content=ft.Text("LOGOUT", size=10, weight="bold", color="white"), padding=8, bgcolor="#883333", border=ft.border.all(1, "white"), on_click=salir_sistema))
        else:
            botones.append(ft.Container(content=ft.Text("LOGIN", size=10, weight="bold", color="white"), padding=8, bgcolor="#333344", border=ft.border.all(1, "white"), on_click=abrir_modal_login))
        
        contenedor_botones = ft.Container(content=ft.Row(botones, spacing=5), bottom=15, right=15)
        return ft.Stack([contenedor_fondo, ft.Container(content=contenido_vista, padding=15, expand=True), contenedor_botones, capa_oscura_login], expand=True)

    def crear_banner_retro():
        logo_izq = ft.Image(src="assets/logo.png", width=60, height=60, fit=ft.ImageFit.CONTAIN)
        logo_der = ft.Image(src="assets/logo.png", width=60, height=60, fit=ft.ImageFit.CONTAIN)
        return ft.Container(height=140, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, BORDE_PASTEL), padding=10, margin=ft.margin.only(bottom=15), content=ft.Stack([
            ft.Row([ft.Text(" 🌟 ✨ ", size=16, color="#A3B8CC"), ft.Text(" ✨ 🌟 ", size=16, color="#A3B8CC")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, top=45), 
            ft.Row([logo_izq, ft.Column([ft.Text("PROYECTO PAEC", size=28, weight="bold", color="#FFFFFF"), ft.Text("~ * Bienvenidx * ~", size=13, italic=True, color="#BCD4EC"), ft.Text("!!!", size=11, color="#F1DF12", weight="bold", italic=True)], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2), logo_der], alignment=ft.MainAxisAlignment.CENTER, spacing=20)
        ]))

    def mostrar_alerta_acceso(e):
        def cerrar_alerta(e):
            page.close(dlg)
        dlg = ft.AlertDialog(title=ft.Text("ACCESO RESTRINGIDO", color="#FFD700"), content=ft.Text("Es necesario iniciar sesión para continuar explorando este apartado."), actions=[ft.TextButton("Entendido", on_click=cerrar_alerta)], actions_alignment=ft.MainAxisAlignment.END)
        page.open(dlg)

    def crear_tarjeta_asignatura(titulo, descripcion, color_borde, on_click_func):
        def manejador_click(e):
            if usuario_actual["username"]:
                on_click_func(e)
            else:
                mostrar_alerta_acceso(e)
        return ft.Container(padding=12, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, color_borde), border_radius=4, on_click=manejador_click, expand=True, content=ft.Column([ft.Text(f"📌 {titulo}", size=13, weight="bold", color="#00FFFF", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS), ft.Text(descripcion, size=11, color="#FFFFFF"), ft.Text("[ Entrar_ ]", size=11, color="#FF66B2", weight="bold")], spacing=4, alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

    def abrir_perfil(e):
        datos = obtener_datos_usuario(usuario_actual["username"])
        nombre_field = ft.TextField(label="Nombre", value=datos[0] if datos else "Sin nombre", **ESTILO_INPUT)
        bio_field = ft.TextField(label="Biografía", value=datos[1] if datos else "...", multiline=True, **ESTILO_INPUT)
        def guardar_cambios(e):
            actualizar_perfil_db(usuario_actual["username"], nombre_field.value, bio_field.value)
            page.open(ft.SnackBar(ft.Text("Perfil actualizado")))
        contenido_perfil = ft.Column([ft.Text(f"👤 PERFIL: {usuario_actual['username']}", size=20, weight="bold", color="white"), nombre_field, bio_field, ft.Container(height=10), ft.ElevatedButton("Guardar Cambios", on_click=guardar_cambios), ft.TextButton("Volver al Menú", on_click=lambda e: cargar_menu())], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15, tight=True)
        tarjeta_perfil = ft.Container(content=contenido_perfil, padding=25, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, BORDE_PASTEL), border_radius=4, width=400)
        page.clean()
        page.add(aplicar_fondo_total(ft.Container(content=tarjeta_perfil, alignment=ft.alignment.center)))

    def abrir_seccion(nombre, contenido, imagenes=None, pie_foto=None, ruta_doc=None, nombre_archivo="", ancho_img=450):
        page.clean()
        elementos = [ft.Container(content=ft.Row([ft.Text(f" 📂 C:\\PAEC\\{nombre}.txt", color="white", size=12, weight="bold"), ft.Text("[X] ", color="white", size=12, weight="bold")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), bgcolor="#4A4A5A", padding=4), ft.Container(height=5)]
        elementos.append(ft.Text(contenido, size=13, color=COLOR_TEXTO))
        if ruta_doc:
            elementos.append(ft.Container(height=10))
            elementos.append(ft.Container(content=ft.ElevatedButton(f"📄 ABRIR {nombre_archivo}", on_click=lambda e: abrir_archivo_externo(ruta_doc)), alignment=ft.alignment.center))
        elementos.append(ft.Container(height=10))
        if imagenes:
            lista_imgs = imagenes if isinstance(imagenes, list) else [imagenes]
            row_imagenes = ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=10)
            for img in lista_imgs:
                bloque_imagen = ft.Column([ft.Image(src=img, width=ancho_img, fit=ft.ImageFit.CONTAIN), ft.Text(pie_foto, size=14, italic=True, color="white", weight="bold", text_align=ft.TextAlign.CENTER, width=ancho_img) if pie_foto else ft.Container()], horizontal_alignment=ft.CrossAxisAlignment.CENTER, alignment=ft.MainAxisAlignment.CENTER, tight=True)
                row_imagenes.controls.append(bloque_imagen)
            elementos.append(row_imagenes)
            elementos.append(ft.Container(height=10))
        elementos.append(ft.Container(content=ft.Text("<- VOLVER AL MENU", size=12, weight="bold", color="white"), padding=8, bgcolor="#333344", border=ft.border.all(2, "white"), on_click=lambda e: cargar_menu(), alignment=ft.alignment.center, width=180))
        vista_column = ft.Column([crear_banner_retro(), ft.Container(content=ft.Column(elementos, spacing=10), border=ft.border.all(2, BORDE_PASTEL), padding=15, bgcolor=CBOX_NEGRO_TRANS)], scroll=ft.ScrollMode.AUTO)
        page.add(aplicar_fondo_total(vista_column))

    def cargar_menu():
        page.clean()
        ruta_paec = r"C:\Users\kimna\Desktop\paec\src\assets\documentos\PAEC.docx"
        ruta_proy6 = r"C:\Users\kimna\Desktop\paec\src\assets\documentos\Proyecto6.docx"
        card2 = crear_tarjeta_asignatura("Humanidades", RESUMEN_HUMAN, "#B19FFB", lambda e: abrir_seccion("Humanidades", TXT_HUMANIDADES, ["assets/triptico_humanidades.jpeg"], "Tríptico de Humanidades", ancho_img=700))
        card3 = crear_tarjeta_asignatura("Organismos, Estructuras...", RESUMEN_ORGA, "#50C878", lambda e: abrir_seccion("Organismos", TXT_ORGANISMOS, None, ruta_doc=ruta_paec, nombre_archivo="PAEC.docx"))
        card4 = crear_tarjeta_asignatura("Conciencia Histórica III", RESUMEN_HIST, "#FF9933", lambda e: abrir_seccion("Historia", TXT_HISTORIA, ["assets/fao.png"], "Imagen FAO"))
        card5 = crear_tarjeta_asignatura("Temas Selectos de Matemáticas", RESUMEN_MATE, "#3399FF", lambda e: abrir_seccion("Matemáticas", TXT_MATEMATICAS, ["assets/PAEC-PEC1.png", "assets/PAEC-PEC2.png"]))
        card6 = crear_tarjeta_asignatura("Movimiento y Estabilidad", RESUMEN_MOVI, "#D2B4DE", lambda e: abrir_seccion("Movimiento", TXT_MOVIMIENTO, None, ruta_doc=ruta_proy6, nombre_archivo="Proyecto6.docx"))
        vista_menu = ft.ListView([crear_banner_retro(), ft.Row([ft.Text("📁 MENU PRINCIPAL / DIRECTORIO", size=14, weight="bold", color="#BCD4EC"), ft.Container(content=ft.Text("VISITOR COUNT: 000124", size=11, color="#39FF14", weight="bold"), bgcolor="black", padding=5, border=ft.border.all(1, BORDE_PASTEL))], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), ft.Divider(color=BORDE_PASTEL, height=2), ft.Container(content=ft.Text("Este espacio demuestra cómo los hábitos saludables impactan en tu rendimiento.", size=13, color="#FFFFFF"), padding=10, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(1, "#444444")), ft.Container(height=5), ft.Row([card2, card3], spacing=15), ft.Container(height=5), ft.Row([card4, card5], spacing=15), ft.Container(height=5), ft.Row([card6], spacing=15), ft.Container(height=15), ft.Divider(color=BORDE_PASTEL, height=2), ft.Container(height=10), ft.Row([ft.Container(content=ft.Text("<- VOLVER A BIENVENIDA", size=12, weight="bold", color="white"), padding=10, bgcolor="#333344", border=ft.border.all(2, "white"), on_click=lambda e: pantalla_bienvenida(), alignment=ft.alignment.center, width=220)], alignment=ft.MainAxisAlignment.CENTER), ft.Container(height=25)], spacing=10)
        page.add(aplicar_fondo_total(vista_menu))

    def pantalla_bienvenida():
        page.clean()
        btn_entrar = ft.Container(content=ft.Text("== ENTRAR AL MENU ==", size=13, weight="bold", color="white"), padding=12, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, "white"), on_click=lambda e: cargar_menu(), alignment=ft.alignment.center, width=240)
        btn_acerca_proyecto = ft.Container(content=ft.Text("📄 ACERCA DEL PROYECTO", size=13, weight="bold", color="white"), padding=12, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, "white"), on_click=lambda e: abrir_seccion("Acerca_del_Proyecto", TXT_DATOS_PROYECTO), alignment=ft.alignment.center, width=240)
        btn_inspo = ft.Container(content=ft.Text("📟 INSPO ESTILOS", size=12, weight="bold", color="white"), padding=12, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, "white"), on_click=lambda e: abrir_seccion("Inspiracion_Diseno", TXT_INSPO_MYSPACE, ["assets/qr.jpeg", "assets/MySpacereference.jpg"], "Referencias de diseño inspiradas en MySpace"), alignment=ft.alignment.center, width=240)
        vista_inicio = ft.Column([crear_banner_retro(), ft.Container(height=15), ft.Text("WELCOME TO PAEC NAVIGATOR", size=20, weight="bold", text_align="center", color="white"), ft.Container(content=ft.Text('"Tu salud es tu mejor herramienta para alcanzar tus metas."', size=14, weight="bold", italic=True, text_align=ft.TextAlign.CENTER, color="#FFFFFF"), border=ft.border.all(1, BORDE_PASTEL), padding=12, bgcolor=CBOX_NEGRO_TRANS, width=540, alignment=ft.alignment.center), ft.Container(height=25), ft.Row([ft.Container(content=ft.Column([ft.Text("⚡ [ ACCESO AL SISTEMA ] ⚡", size=12, color=BORDE_PASTEL, weight="bold"), ft.Divider(color=BORDE_PASTEL, height=10), btn_entrar, btn_acerca_proyecto, btn_inspo], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12), bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, BORDE_PASTEL), padding=20, width=320, alignment=ft.alignment.center)], alignment=ft.MainAxisAlignment.CENTER)], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10)
        page.add(aplicar_fondo_total(vista_inicio))

    pantalla_bienvenida()

if __name__ == "__main__":
    ft.app(target=main)