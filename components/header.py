
import flet as ft

AZUL = "#07518D"
LARANJA = "#FF6A00"
BRANCO = "#FFFFFF"


def criar_cabecalho(
    campo_pesquisa,
    contador_carrinho,
    abrir_carrinho,
    campo_cep,
    consultar_cep,
    texto_endereco,
    abrir_perfil,
    abrir_favoritos,
):
    logo = ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    "VTechStore",
                    size=29,
                    weight=ft.FontWeight.BOLD,
                    color=BRANCO,
                ),
                ft.Text(
                    "Tecnologia que conecta",
                    size=11,
                    color="#DCEBFF",
                ),
            ],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        width=180,
    )

    entrega = ft.Column(
        [
            ft.Text(
                "📍 Enviar para",
                size=12,
                color="#DCEBFF",
            ),
            ft.Row(
                [
                    campo_cep,
                    ft.IconButton(
                        icon=ft.Icons.SEARCH,
                        icon_color=BRANCO,
                        tooltip="Consultar CEP",
                        on_click=consultar_cep,
                    ),
                ],
                spacing=0,
            ),
            texto_endereco,
        ],
        spacing=2,
        width=180,
    )

    carrinho = ft.Container(
        content=ft.Row(
            [
                ft.Icon(
                    ft.Icons.SHOPPING_CART,
                    color=BRANCO,
                    size=25,
                ),
                ft.Text(
                    "Carrinho",
                    color=BRANCO,
                    weight=ft.FontWeight.BOLD,
                    size=13,
                ),
                ft.Container(
                    content=contador_carrinho,
                    bgcolor=LARANJA,
                    padding=ft.Padding.symmetric(
                        horizontal=8,
                        vertical=4,
                    ),
                    border_radius=20,
                ),
            ],
            spacing=7,
        ),
        on_click=abrir_carrinho,
        padding=10,
        border_radius=10,
    )

    return ft.Container(
        content=ft.Row(
            [
                logo,
                entrega,
                ft.Container(
                    content=campo_pesquisa,
                    expand=True,
                ),
                ft.IconButton(
                    icon=ft.Icons.PERSON,
                    icon_color=BRANCO,
                    tooltip="Minha conta",
                    on_click=abrir_perfil,
                ),
                ft.IconButton(
                    icon=ft.Icons.FAVORITE_BORDER,
                    icon_color=BRANCO,
                    tooltip="Favoritos",
                    on_click=abrir_favoritos,
                ),
                carrinho,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=15,
        ),
        bgcolor=AZUL,
        padding=ft.Padding.symmetric(
            horizontal=25,
            vertical=18,
        ),
    )
