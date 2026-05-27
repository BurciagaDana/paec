import flet as ft
import os
import sqlite3

# ==========================================
# 1. CONFIGURACIÓN, ESTILOS Y TEXTOS
# ==========================================
BG_RESPALDO = "#1A1A24"            
CBOX_NEGRO_TRANS = "#E60A0A0F"  
BORDE_PASTEL = "#BCD4EC"        
COLOR_TEXTO = "#FFFFFF"        

RESUMEN_MATE = "Aplicación de modelos cuantitativos y análisis de datos para decisiones informadas."

TXT_SOCIOEMOCIONAL = "🌟 OBJETIVO DEL MÓDULO:\nDesarrollar herramientas de autorregulación, inteligencia emocional y gestión de la ansiedad."
TXT_HUMANIDADES = "🌟 OBJETIVO DEL MÓDULO:\nAnalizar críticamente la ética y los valores universales."
TXT_ORGANISMOS = "🌟 OBJETIVO DEL MÓDULO:\nComprender los mecanismos biológicos fundamentales."
TXT_HISTORIA = "🌟 OBJETIVO DEL MÓDULO:\nDesarrollar una conciencia histórica profunda."
TXT_MATEMATICAS = "🌟 OBJETIVO DEL MÓDULO:\nAplicar modelos cuantitativos y análisis de datos."
TXT_MOVIMIENTO = "🌟 OBJETIVO DEL MÓDULO:\nIntegrar la física del movimiento con el mantenimiento preventivo."
TXT_DATOS_PROYECTO = "🍔 DATOS GENERALES DEL SISTEMA:\nProyecto PAEC para unificar salud y desempeño académico."
TXT_INSPO_MYSPACE = "📟 DETRÁS DE LA INTERFAZ:\nTributo a la estética Web 1.0 y 2.0."

# ==========================================
# 2. GESTIÓN DE BASE DE DATOS
# ==========================================
def init_db():
    conn = sqlite3.connect("paec_users.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, email TEXT UNIQUE, password TEXT)")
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

# ==========================================
# 3. COMPONENTES DE DISEÑO Y UI
# ==========================================
def abrir_modal_login(page: ft.Page):
    estilo_input = {"width": 260, "height": 48, "bgcolor": "#13131A", "color": "white", "border_color": "#444454", "focused_border_color": "#00FFFF", "border_radius": 4, "border_width": 1, "label_style": ft.TextStyle(color="#A3B8CC", size=12)}
    txt_user = ft.TextField(label="Usuario o Correo", **estilo_input)
    txt_email = ft.TextField(label="Correo Electrónico", visible=False, **estilo_input)
    txt_pass = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, **estilo_input)
    
    def cambiar_modo(e):
        if modo_selector.value == "REGISTRO":
            txt_email.visible = True
            txt_user.label = "Nombre de Usuario"
        else:
            txt_email.visible = False
            txt_user.label = "Usuario o Correo"
        page.update()

    modo_selector = ft.Dropdown(value="LOGIN", options=[ft.dropdown.Option("LOGIN"), ft.dropdown.Option("REGISTRO")], width=260, height=48, bgcolor="#13131A", border_color="#444454", color="white", alignment=ft.alignment.center_left, on_change=cambiar_modo)

    def cerrar_modal(e):
        page.overlay.remove(login_overlay)
        page.update()

    def procesar_accion(e):
        if not txt_user.value or not txt_pass.value:
            page.show_snack_bar(ft.SnackBar(ft.Text("Por favor, llena los campos.")))
            return
        if modo_selector.value == "REGISTRO":
            exito, mensaje = registrar_usuario(txt_user.value, txt_email.value, txt_pass.value)
            page.show_snack_bar(ft.SnackBar(ft.Text(mensaje)))
        else:
            if verificar_usuario(txt_user.value, txt_pass.value):
                page.show_snack_bar(ft.SnackBar(ft.Text("¡Acceso concedido!")))
            else:
                page.show_snack_bar(ft.SnackBar(ft.Text("Credenciales incorrectas.")))
        cerrar_modal(None)

    tarjeta_login = ft.Container(padding=24, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, BORDE_PASTEL), border_radius=4, width=310, content=ft.Column([ft.Text("📌 ACCESO", size=13, weight="bold", color="#00FFFF"), modo_selector, txt_user, txt_email, txt_pass, ft.Row([ft.TextButton("Confirmar", on_click=procesar_accion, style=ft.ButtonStyle(color="#FF66B2")), ft.TextButton("Cerrar", on_click=cerrar_modal, style=ft.ButtonStyle(color="white"))], alignment=ft.MainAxisAlignment.END)], spacing=12))
    login_overlay = ft.Container(content=tarjeta_login, alignment=ft.alignment.center, bgcolor="#B3000000", width=page.width, height=page.height)
    page.overlay.append(login_overlay)
    page.update()

def aplicar_fondo_total(contenido_vista, page: ft.Page):
    btn_login = ft.Container(content=ft.Text("👤 LOGIN", size=10, weight="bold", color="white"), padding=8, bgcolor="#333344", border=ft.border.all(1, "white"), on_click=lambda e: abrir_modal_login(page), bottom=15, right=15)
    return ft.Stack([ft.Container(bgcolor=BG_RESPALDO, expand=True), ft.Container(content=contenido_vista, padding=15, expand=True), btn_login], expand=True)

def crear_banner_retro():
    return ft.Container(height=140, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, BORDE_PASTEL), padding=10, margin=ft.margin.only(bottom=15), content=ft.Column([ft.Text("PROYECTO PAEC", size=28, weight="bold", color="#FFFFFF"), ft.Text("~ * Bienvenidx * ~", size=13, italic=True, color="#BCD4EC")], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER))

def crear_tarjeta_asignatura(titulo, descripcion, color_borde, on_click_func):
    return ft.Container(padding=12, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, color_borde), border_radius=4, on_click=on_click_func, expand=True, min_height=200, content=ft.Column([ft.Text(f"📌 {titulo}", size=13, weight="bold", color="#00FFFF"), ft.Text(descripcion, size=11, color="#FFFFFF"), ft.Text("[ Entrar_ ]", size=11, color="#FF66B2", weight="bold")], spacing=4, alignment=ft.MainAxisAlignment.SPACE_BETWEEN))

# ==========================================
# 4. LÓGICA PRINCIPAL
# ==========================================
def main(page: ft.Page):
    init_db()
    page.title = "★ PROYECTO PAEC ★"
    page.window_width = 950
    page.window_height = 750
    page.padding = 0  
    page.bgcolor = BG_RESPALDO
    page.theme = ft.Theme(font_family="Courier New", visual_density=ft.ThemeVisualDensity.COMPACT)

    # DEFINICIÓN ROBUSTA: acepta nombre, contenido, una lista opcional de imágenes y cualquier otro parámetro extra
    def abrir_seccion(nombre, contenido, imagenes=None):
        page.clean()
        elementos = [
            ft.Container(
                content=ft.Row([ft.Text(f" 📂 C:\\PAEC\\{nombre}.txt", color="white", size=12, weight="bold")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 
                bgcolor="#4A4A5A", padding=4
            ), 
            ft.Container(height=5), 
            ft.Text(contenido, size=13, color=COLOR_TEXTO)
        ]
        
        # Aquí verificamos que imagenes sea una lista antes de intentar mostrarla
        if imagenes and isinstance(imagenes, list):
            for img in imagenes:
                elementos.append(ft.Image(src=img, width=400, fit=ft.ImageFit.CONTAIN))
                
        elementos.extend([
            ft.Container(height=10), 
            ft.Container(
                content=ft.Text("<- VOLVER AL MENU", size=12, weight="bold", color="white"), 
                padding=8, bgcolor="#333344", border=ft.border.all(2, "white"), 
                on_click=lambda e: cargar_menu(), alignment=ft.alignment.center, width=180
            )
        ])
        
        vista_column = ft.Column(
            [crear_banner_retro(), ft.Container(content=ft.Column(elementos, spacing=10), border=ft.border.all(2, BORDE_PASTEL), padding=15, bgcolor=CBOX_NEGRO_TRANS)], 
            scroll=ft.ScrollMode.AUTO
        )
        page.add(aplicar_fondo_total(vista_column, page))

    def cargar_menu():
        page.clean()
        card1 = crear_tarjeta_asignatura("Socioemocional", TXT_SOCIOEMOCIONAL, "#FF66B2", lambda e: abrir_seccion("Socioemocional", TXT_SOCIOEMOCIONAL))
        card2 = crear_tarjeta_asignatura("Humanidades", TXT_HUMANIDADES, "#B19FFB", lambda e: abrir_seccion("Humanidades", TXT_HUMANIDADES))
        card3 = crear_tarjeta_asignatura("Organismos, Estructuras...", TXT_ORGANISMOS, "#50C878", lambda e: abrir_seccion("Organismos", TXT_ORGANISMOS))
        card4 = crear_tarjeta_asignatura("Conciencia Histórica III", TXT_HISTORIA, "#FF9933", lambda e: abrir_seccion("Historia", TXT_HISTORIA))
        
        # AQUÍ ESTÁ EL CAMBIO: Se usa la lista con corchetes []
       # Fíjate que ahora todo lo que está entre [ ] es UN SOLO argumento (la lista de imágenes)
# Fíjate que ahora todo lo que está entre [ ] es UN SOLO argumento (la lista de imágenes)
        card5 = crear_tarjeta_asignatura("Temas Selectos de Matemáticas", RESUMEN_MATE, "#3399FF", lambda e: abrir_seccion("Matemáticas", TXT_MATEMATICAS, ["assets/PAEC-PEC1.png", "assets/PAEC-PEC2.png"]))
        
        card6 = crear_tarjeta_asignatura("Movimiento y Estabilidad", TXT_MOVIMIENTO, "#D2B4DE", lambda e: abrir_seccion("Movimiento", TXT_MOVIMIENTO))

        vista_menu = ft.ListView([crear_banner_retro(), ft.Row([ft.Text("📁 MENU PRINCIPAL", size=14, weight="bold", color="#BCD4EC")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), ft.Divider(color=BORDE_PASTEL, height=2), ft.Row([card1, card2], spacing=15), ft.Container(height=5), ft.Row([card3, card4], spacing=15), ft.Container(height=5), ft.Row([card5, card6], spacing=15), ft.Container(height=15)], spacing=10)
        page.add(aplicar_fondo_total(vista_menu, page))

    def pantalla_bienvenida():
        page.clean()
        btn_entrar = ft.Container(content=ft.Text("== ENTRAR AL MENU ==", size=13, weight="bold", color="white"), padding=12, bgcolor=CBOX_NEGRO_TRANS, border=ft.border.all(2, "white"), on_click=lambda e: cargar_menu(), alignment=ft.alignment.center, width=240)
        vista_inicio = ft.Column([crear_banner_retro(), ft.Container(height=15), ft.Text("WELCOME TO PAEC NAVIGATOR", size=20, weight="bold", text_align="center", color="white"), ft.Container(content=ft.Text('"Tu salud es tu mejor herramienta."', size=14, weight="bold", italic=True, color="#FFFFFF"), border=ft.border.all(1, BORDE_PASTEL), padding=12, bgcolor=CBOX_NEGRO_TRANS, width=540, alignment=ft.alignment.center), ft.Container(height=25), ft.Row([btn_entrar], alignment=ft.MainAxisAlignment.CENTER)], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10, expand=True)
        page.add(aplicar_fondo_total(vista_inicio, page))

    pantalla_bienvenida()

if __name__ == "__main__":
    ft.app(target=main)