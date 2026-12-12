import flet as ft

AZUL = "#07518D"
LARANJA = "#FF6A00"
BRANCO = "#FFFFFF"
TEXTO = "#202938"


def formatar_moeda(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def criar_card_produto(
    produto,
    adicionar_carrinho,
    abrir_detalhes,
    alternar_favorito,
    esta_favoritado,
):
    icone_produto = getattr(ft.Icons, produto["icone"], ft.Icons.DEVICES)
    favorito = esta_favoritado(produto)

    botao_favorito = ft.IconButton(
        icon=ft.Icons.FAVORITE if favorito else ft.Icons.FAVORITE_BORDER,
        icon_color="#D32F2F" if favorito else "#777777",
        tooltip="Remover dos favoritos" if favorito else "Adicionar aos favoritos",
        on_click=lambda e, p=produto: alternar_favorito(p),
    )

    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Text("🔥 Destaque", size=11, color=LARANJA),
                        ft.Container(expand=True),
                        ft.Container(
                            content=ft.Text(
                                produto["desconto"],
                                color=BRANCO,
                                weight=ft.FontWeight.BOLD,
                            ),
                            bgcolor=LARANJA,
                            padding=8,
                            border_radius=8,
                        ),
                        botao_favorito,
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(
                    content=ft.Icon(icone_produto, size=75, color=AZUL),
                    height=140,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(
                    produto["nome"],
                    size=14,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO,
                    max_lines=2,
                ),
                ft.Text(f"⭐ {produto['avaliacao']} | Produto bem avaliado", size=11),
                ft.Text(
                    formatar_moeda(produto["preco_antigo"]),
                    size=12,
                    color="#777777",
                    style=ft.TextStyle(decoration=ft.TextDecoration.LINE_THROUGH),
                ),
                ft.Text(
                    formatar_moeda(produto["preco"]),
                    size=20,
                    color=LARANJA,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.TextButton(
                    "Ver detalhes do produto",
                    on_click=lambda e, p=produto: abrir_detalhes(p),
                ),
                ft.Button(
                    content="🛒 Adicionar ao carrinho",
                    bgcolor=LARANJA,
                    color=BRANCO,
                    expand=True,
                    on_click=lambda e, p=produto: adicionar_carrinho(p),
                ),
            ],
            spacing=10,
        ),
        bgcolor=BRANCO,
        padding=15,
        border_radius=15,
        width=240,
        shadow=ft.BoxShadow(blur_radius=8, color="#16000000", offset=ft.Offset(0, 2)),
    )
