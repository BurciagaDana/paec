import flet as ft
import config
import database

def abrir_modal_login(page: ft.Page):
    txt_user = ft.TextField(label="Usuario o Correo", width=260, bgcolor="#1A1A24", color="white", border_color=config.BORDE_PASTEL)
    txt_email = ft.TextField(label="Correo Electrónico", width=260, bgcolor="#1A1A24", color="white", border_color=config.BORDE_PASTEL, visible=False)
    txt_pass = ft.TextField(label="Contraseña", password=True, can_reveal_password=True, width=260, bgcolor="#1A1A24", color="white", border_color=config.BORDE_PASTEL)
    
    def cambiar_modo(e):
        if modo_selector.value == "REGISTRO":
            txt_email.visible = True
            txt_user.label = "Nombre de Usuario"
        else:
            txt_email.visible = False
            txt_user.label = "Usuario o Correo"
        page.update()

    modo_selector = ft.Dropdown(
        value="LOGIN",
        options=[ft.dropdown.Option("LOGIN"), ft.dropdown.Option("REGISTRO")],
        width=260, bgcolor="#1A1A24", border_color=config.BORDE_PASTEL, color="white",
        on_change=cambiar_modo
    )

    def procesar_accion(e):
        if not txt_user.value or not txt_pass.value:
            page.show_snack_bar(ft.SnackBar(ft.Text("Por favor, llena los campos obligatorios.")))
            return
            
        if modo_selector.value == "REGISTRO":
            if not txt_email.value:
                page.show_snack_bar(ft.SnackBar(ft.Text("Por favor, ingresa tu correo electrónico.")))
                return
            exito, mensaje = database.registrar_usuario(txt_user.value, txt_email.value, txt_pass.value)
            page.show_snack_bar(ft.SnackBar(ft.Text(mensaje)))
        else:
            if database.verificar_usuario(txt_user.value, txt_pass.value):
                page.show_snack_bar(ft.SnackBar(ft.Text(f"Acceso concedido. ¡Hola de nuevo!")))
            else:
                page.show_snack_bar(ft.SnackBar(ft.Text("Usuario/Correo o contraseña incorrectos.")))
        
        page.close(dlg)

    contenido_login_retro = ft.Container(
        padding=20,
        bgcolor=config.CBOX_NEGRO_TRANS,
        border=ft.border.all(2, config.BORDE_PASTEL),
        border_radius=4,
        content=ft.Column([
            ft.Text("📌 ACCESO AL SISTEMA", size=14, weight="bold", color="#00FFFF"),
            modo_selector,
            txt_user, 
            txt_email,
            txt_pass,
            ft.Row([
                ft.TextButton("Confirmar", on_click=procesar_accion, style=ft.ButtonStyle(color="#FF66B2")),
                ft.TextButton("Cerrar", on_click=lambda e: page.close(dlg), style=ft.ButtonStyle(color="white"))
            ], alignment=ft.MainAxisAlignment.END, spacing=10)
        ], spacing=15, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
    )

    dlg = ft.AlertDialog(
        content=contenido_login_retro,
        bgcolor=ft.colors.TRANSPARENT, 
        content_padding=0
    )
    page.dialog = dlg
    dlg.open = True
    page.update()

def aplicar_fondo_total(contenido_vista, page: ft.Page):
    btn_login = ft.Container(
        content=ft.Text("👤 LOGIN", size=10, weight="bold", color="white"),
        padding=8, bgcolor="#333344", border=ft.border.all(1, "white"),
        on_click=lambda e: abrir_modal_login(page),
        bottom=15, right=15
    )
    return ft.Stack([
        ft.Image(src="wall.png", fit=ft.ImageFit.COVER, expand=True, width=page.window_width, height=page.window_height),
        ft.Container(content=contenido_vista, padding=15, expand=True),
        btn_login
    ], expand=True)

def crear_banner_retro():
    return ft.Container(
        height=140, bgcolor=config.CBOX_NEGRO_TRANS, border=ft.border.all(2, config.BORDE_PASTEL), padding=10, margin=ft.margin.only(bottom=15),
        content=ft.Stack([
            ft.Row([ft.Text(" 🌟 ✨ ", size=16, color="#A3B8CC"), ft.Text(" ✨ 🌟 ", size=16, color="#A3B8CC")], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, top=45),
            ft.Row([
                ft.Image(src="logo.png", width=70, height=70),
                ft.Column([
                    ft.Text("PROYECTO PAEC", size=28, weight="bold", color="#FFFFFF"),
                    ft.Text("~ * Bienvenidx * ~", size=13, italic=True, color="#BCD4EC"),
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
                ft.Image(src="logo.png", width=70, height=70),
            ], alignment=ft.MainAxisAlignment.CENTER, spacing=20),
            ft.Container(content=ft.Image(src="heart_wings.gif", width=60, height=60, fit=ft.ImageFit.CONTAIN), top=-5, right=10)
        ])
    )

def crear_tarjeta_asignatura(titulo, descripcion, color_borde, on_click_func):
    return ft.Container(
        padding=12, bgcolor=config.CBOX_NEGRO_TRANS, border=ft.border.all(2, color_borde), border_radius=4, on_click=on_click_func, expand=True, height=140,  
        content=ft.Column([
            ft.Text(f"📌 {titulo}", size=13, weight="bold", color="#00FFFF", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
            ft.Text(descripcion, size=11, color="#FFFFFF", max_lines=3, overflow=ft.TextOverflow.ELLIPSIS),
            ft.Text("[ Entrar_ ]", size=11, color="#FF66B2", weight="bold")
        ], spacing=4, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
    )