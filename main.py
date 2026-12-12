import flet as ft
import json
import sqlite3
import urllib.request
from pathlib import Path

from database.produtos import (
    inicializar_produtos,
    listar_produtos,
    buscar_produtos,
    filtrar_categoria,
)
from components.header import criar_cabecalho
from components.card_produto import criar_card_produto
from database.conexao import conectar, criar_tabelas
from datetime import datetime
import uuid

AZUL = "#07518D"
LARANJA = "#FF6A00"
BRANCO = "#FFFFFF"
FUNDO = "#F2F5F9"
TEXTO = "#202938"

CATEGORIAS = [
    "Hardware",
    "Computadores",
    "Periféricos",
    "Games",
    "Redes",
    "Acessórios",
    "Áudio",
]

IMAGENS_CATEGORIAS = {
    "Hardware": "images/hardware.png",
    "Computadores": "images/computadores.png",
    "Periféricos": "images/perifericos.png",
    "Games": "images/games.png",
    "Redes": "images/redes.png",
    "Acessórios": "images/acessorios.png",
    "Áudio": "images/audio.png",
}


def formatar_moeda(valor):
    return f"R$ {valor:,.2f}".replace(
        ",", "X"
    ).replace(".", ",").replace("X", ".")


def main(page: ft.Page):
    page.title = "VTechStore | Tecnologia que conecta"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = FUNDO
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO
    page.window.width = 1300
    page.window.height = 850
    page.window.min_width = 1000
    page.window.min_height = 650

    criar_tabelas()
    inicializar_produtos()

    produtos = listar_produtos()
    carrinho = []

    ARQUIVO_FAVORITOS = Path(__file__).resolve().parent / "favoritos.json"
    ARQUIVO_PERFIL = Path(__file__).resolve().parent / "perfil_cliente.json"

    def carregar_json(caminho, padrao):
        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                return json.load(arquivo)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return padrao

    def salvar_json(caminho, dados):
        with open(caminho, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=4)

    favoritos_ids = set(carregar_json(ARQUIVO_FAVORITOS, []))
    perfil_cliente = carregar_json(ARQUIVO_PERFIL, {})

    contador_carrinho = ft.Text(
        "0",
        color=BRANCO,
        weight=ft.FontWeight.BOLD,
        size=15,
    )

    campo_pesquisa = ft.TextField(
        hint_text="O que você está procurando?",
        prefix_icon=ft.Icons.SEARCH,
        bgcolor=BRANCO,
        border_radius=10,
        border_color="#DCE3EB",
        expand=True,
        height=45,
        text_size=14,
    )

    campo_cep = ft.TextField(
        hint_text="Digite seu CEP",
        width=125,
        height=38,
        text_size=12,
        color=BRANCO,
        border_color="#8DB5D8",
        focused_border_color=LARANJA,
        border_radius=8,
        content_padding=8,
    )

    texto_endereco = ft.Text(
        "Consulte para ver a região de entrega",
        size=10,
        color="#DCEBFF",
        max_lines=2,
    )

    def consultar_cep(e):
        cep = "".join(
            caractere for caractere in (campo_cep.value or "")
            if caractere.isdigit()
        )

        if len(cep) != 8:
            texto_endereco.value = "CEP deve conter 8 números."
            texto_endereco.color = "#FFD1B3"
            page.update()
            return

        try:
            url = f"https://viacep.com.br/ws/{cep}/json/"
            requisicao = urllib.request.Request(
                url,
                headers={"User-Agent": "VTechStore/1.0"},
            )

            with urllib.request.urlopen(requisicao, timeout=8) as resposta:
                dados = json.loads(resposta.read().decode("utf-8"))

            if dados.get("erro"):
                texto_endereco.value = "CEP não encontrado."
                texto_endereco.color = "#FFD1B3"
            else:
                logradouro = dados.get("logradouro", "")
                bairro = dados.get("bairro", "")
                cidade = dados.get("localidade", "")
                uf = dados.get("uf", "")

                partes = [parte for parte in [logradouro, bairro] if parte]
                endereco = ", ".join(partes)

                if not endereco:
                    endereco = cidade

                texto_endereco.value = f"{endereco} | {cidade} - {uf}"
                texto_endereco.color = "#FFFFFF"

        except Exception:
            texto_endereco.value = "Falha na consulta. Verifique a internet."
            texto_endereco.color = "#FFD1B3"

        page.update()

    grade_produtos = ft.ResponsiveRow(
        columns=12,
        spacing=15,
        run_spacing=15,
    )

    texto_resultado = ft.Text(
        "Confira nossas ofertas",
        size=20,
        weight=ft.FontWeight.BOLD,
        color=TEXTO,
    )

    categoria_selecionada = "Todos"

    def atualizar_contador():
        quantidade = sum(
            item["quantidade"] for item in carrinho
        )
        contador_carrinho.value = str(quantidade)
        page.update()

    def adicionar_carrinho(produto):
        encontrado = False

        for item in carrinho:
            if item["id"] == produto["id"]:
                item["quantidade"] += 1
                encontrado = True
                break

        if not encontrado:
            carrinho.append({
                **produto,
                "quantidade": 1,
            })

        atualizar_contador()

        notificacao = ft.SnackBar(
            content=ft.Text(
                f"🛒 {produto['nome']} adicionado ao carrinho!"
            ),
            bgcolor=AZUL,
            duration=2500,
        )
        page.show_dialog(notificacao)

    def adicionar_detalhes_ao_carrinho(produto):
        adicionar_carrinho(produto)
        page.pop_dialog()

    def abrir_detalhes(produto):
        imagem = IMAGENS_CATEGORIAS.get(
            produto["categoria"],
            "images/hardware.png",
        )

        icone_produto = getattr(
            ft.Icons,
            produto["icone"],
            ft.Icons.DEVICES,
        )

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text(produto["nome"]),
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Image(
                            src=imagem,
                            width=300,
                            height=200,
                            fit=ft.BoxFit.CONTAIN,
                        ),
                        ft.Icon(
                            icone_produto,
                            size=40,
                            color=AZUL,
                        ),
                        ft.Text(
                            produto["categoria"],
                            color="#777777",
                        ),
                        ft.Text(
                            f"⭐ {produto['avaliacao']} | Avaliação dos clientes",
                        ),
                        ft.Text(
                            formatar_moeda(produto["preco_antigo"]),
                            color="#777777",
                            style=ft.TextStyle(
                                decoration=ft.TextDecoration.LINE_THROUGH,
                            ),
                        ),
                        ft.Text(
                            formatar_moeda(produto["preco"]),
                            size=25,
                            color=LARANJA,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            f"Oferta especial: {produto['desconto']}",
                            color=LARANJA,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Text(
                            "Produto disponível para compra na VTechStore."
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    tight=True,
                    spacing=15,
                ),
                width=350,
            ),
            actions=[
                ft.TextButton(
                    "Voltar à loja",
                    on_click=lambda e: page.pop_dialog(),
                ),
                ft.Button(
                    "Adicionar ao carrinho",
                    bgcolor=LARANJA,
                    color=BRANCO,
                    on_click=lambda e: adicionar_detalhes_ao_carrinho(produto),
                ),
            ],
        )

        page.show_dialog(dialogo)

    def esta_favoritado(produto):
        return str(produto["id"]) in favoritos_ids

    def alternar_favorito(produto):
        identificador = str(produto["id"])
        if identificador in favoritos_ids:
            favoritos_ids.remove(identificador)
            mensagem = "Produto removido dos favoritos."
        else:
            favoritos_ids.add(identificador)
            mensagem = "Produto adicionado aos favoritos!"

        salvar_json(ARQUIVO_FAVORITOS, sorted(favoritos_ids))
        atualizar_grade(produtos_visiveis())
        page.snack_bar = ft.SnackBar(
            content=ft.Text(mensagem),
            bgcolor=AZUL,
        )
        page.snack_bar.open = True
        page.update()

    def produtos_visiveis():
        termo = (campo_pesquisa.value or "").strip()
        if termo:
            lista = buscar_produtos(termo)
        elif categoria_selecionada == "Todos":
            lista = listar_produtos()
        else:
            lista = filtrar_categoria(categoria_selecionada)

        if categoria_selecionada != "Todos":
            lista = [
                produto for produto in lista
                if produto["categoria"] == categoria_selecionada
            ]
        return lista

    def abrir_favoritos(e=None):
        lista_favoritos = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO)

        def atualizar_lista():
            lista_favoritos.controls.clear()
            favoritos = [
                produto for produto in listar_produtos()
                if str(produto["id"]) in favoritos_ids
            ]

            if not favoritos:
                lista_favoritos.controls.append(
                    ft.Text("Você ainda não tem produtos favoritos.")
                )

            for produto in favoritos:
                lista_favoritos.controls.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Column(
                                    [
                                        ft.Text(produto["nome"], weight=ft.FontWeight.BOLD),
                                        ft.Text(formatar_moeda(produto["preco"]), color=LARANJA),
                                    ],
                                    expand=True,
                                    spacing=4,
                                ),
                                ft.TextButton(
                                    "Adicionar ao carrinho",
                                    on_click=lambda ev, p=produto: adicionar_favorito_ao_carrinho(p),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="#D32F2F",
                                    tooltip="Remover dos favoritos",
                                    on_click=lambda ev, p=produto: remover_favorito(p),
                                ),
                            ]
                        ),
                        padding=10,
                        border=ft.Border.all(1, "#E1E6ED"),
                        border_radius=10,
                    )
                )
            page.update()

        def remover_favorito(produto):
            favoritos_ids.discard(str(produto["id"]))
            salvar_json(ARQUIVO_FAVORITOS, sorted(favoritos_ids))
            atualizar_lista()
            atualizar_grade(produtos_visiveis())

        def adicionar_favorito_ao_carrinho(produto):
            adicionar_carrinho(produto)
            page.pop_dialog()

        atualizar_lista()
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Meus favoritos ❤️"),
            content=ft.Container(content=lista_favoritos, width=600, height=400),
            actions=[
                ft.TextButton("Fechar", on_click=lambda ev: page.pop_dialog()),
            ],
        )
        page.show_dialog(dialogo)

    def abrir_perfil(e=None):
        campo_nome = ft.TextField(label="Nome completo", value=perfil_cliente.get("nome", ""))
        campo_email = ft.TextField(label="E-mail", value=perfil_cliente.get("email", ""), keyboard_type=ft.KeyboardType.EMAIL)
        campo_telefone = ft.TextField(label="Telefone", value=perfil_cliente.get("telefone", ""), keyboard_type=ft.KeyboardType.PHONE)
        campo_cep_perfil = ft.TextField(label="CEP", value=perfil_cliente.get("cep", ""), max_length=8, prefix_icon=ft.Icons.LOCATION_ON)

        def salvar_perfil(ev):
            nome = (campo_nome.value or "").strip()
            email = (campo_email.value or "").strip()
            telefone = (campo_telefone.value or "").strip()
            cep_perfil = "".join(c for c in (campo_cep_perfil.value or "") if c.isdigit())

            if not nome or not email:
                page.snack_bar = ft.SnackBar(
                    content=ft.Text("Preencha pelo menos o nome e o e-mail."),
                    bgcolor="#D32F2F",
                )
                page.snack_bar.open = True
                page.update()
                return

            perfil_cliente.update({"nome": nome, "email": email, "telefone": telefone, "cep": cep_perfil})
            salvar_json(ARQUIVO_PERFIL, perfil_cliente)
            page.pop_dialog()
            page.snack_bar = ft.SnackBar(
                content=ft.Text("Perfil salvo com sucesso!"),
                bgcolor="#2E7D32",
            )
            page.snack_bar.open = True
            page.update()

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Minha conta 👤"),
            content=ft.Container(
                content=ft.Column([campo_nome, campo_email, campo_telefone, campo_cep_perfil], tight=True, spacing=12),
                width=400,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda ev: page.pop_dialog()),
                ft.Button("Salvar perfil", bgcolor=LARANJA, color=BRANCO, on_click=salvar_perfil),
            ],
        )
        page.show_dialog(dialogo)

    def abrir_historico(e=None):
        conteudo_historico = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO)
        try:
            with conectar() as conexao:
                pedidos = conexao.execute(
                    "SELECT * FROM pedidos ORDER BY id DESC"
                ).fetchall()
                if not pedidos:
                    conteudo_historico.controls.append(
                        ft.Container(
                            content=ft.Text("Você ainda não realizou nenhuma compra.", color="#667085"),
                            padding=20,
                        )
                    )
                for pedido in pedidos:
                    itens = conexao.execute(
                        "SELECT produto_nome, quantidade, preco_unitario, subtotal FROM itens_pedido WHERE pedido_id = ?",
                        (pedido["id"],),
                    ).fetchall()
                    lista_itens = ft.Column(spacing=4)
                    for item in itens:
                        lista_itens.controls.append(
                            ft.Text(f'{item["produto_nome"]} × {item["quantidade"]} — {formatar_moeda(item["subtotal"])}', size=12)
                        )
                    conteudo_historico.controls.append(
                        ft.Container(
                            content=ft.Column([
                                ft.Row([
                                    ft.Text(pedido["codigo"], weight=ft.FontWeight.BOLD, color=AZUL, expand=True),
                                    ft.Text(formatar_moeda(pedido["total"]), weight=ft.FontWeight.BOLD, color=LARANJA),
                                ]),
                                ft.Text(f'Data: {pedido["data_pedido"]}  |  Status: {pedido["status"]}', size=12),
                                ft.Text(f'Pagamento: {pedido["forma_pagamento"]}  |  CEP: {pedido["cep"]}', size=12),
                                ft.Text(f'Entrega: {pedido["endereco_entrega"]}', size=12),
                                ft.Divider(),
                                ft.Text("Produtos do pedido", weight=ft.FontWeight.BOLD, size=13),
                                lista_itens,
                            ], spacing=7),
                            bgcolor=BRANCO,
                            border=ft.Border.all(1, "#DCE3EB"),
                            border_radius=10,
                            padding=14,
                        )
                    )
        except sqlite3.Error as erro:
            conteudo_historico.controls.append(ft.Text(f"Erro ao carregar histórico: {erro}", color="#D32F2F"))

        dialogo_historico = ft.AlertDialog(
            modal=True,
            title=ft.Text("Meus pedidos 🧾"),
            content=ft.Container(content=conteudo_historico, width=620, height=480),
            actions=[ft.TextButton("Fechar", on_click=lambda ev: page.pop_dialog())],
        )
        page.show_dialog(dialogo_historico)

    def atualizar_grade(lista):
        grade_produtos.controls.clear()

        if not lista:
            grade_produtos.controls.append(
                ft.Container(
                    content=ft.Text(
                        "Nenhum produto encontrado.",
                        size=16,
                        color="#777777",
                    ),
                    padding=30,
                )
            )
        else:
            for produto in lista:
                grade_produtos.controls.append(
                    ft.Container(
                        content=criar_card_produto(
                            produto,
                            adicionar_carrinho,
                            abrir_detalhes,
                            alternar_favorito,
                            esta_favoritado,
                        ),
                        col={
                            "xs": 12,
                            "sm": 6,
                            "md": 4,
                            "lg": 3,
                        },
                    )
                )

        texto_resultado.value = (
            f"{len(lista)} produto(s) encontrado(s)"
        )
        page.update()

    def selecionar_categoria(categoria):
        nonlocal categoria_selecionada

        categoria_selecionada = categoria

        if categoria == "Todos":
            lista = listar_produtos()
        else:
            lista = filtrar_categoria(categoria)

        atualizar_grade(lista)

    def explorar_produtos(e):
        campo_pesquisa.value = ""
        selecionar_categoria("Todos")
        texto_resultado.value = "Todos os produtos disponíveis"
        page.update()

    def pesquisar(e):
        termo = campo_pesquisa.value.strip()

        if termo:
            lista = buscar_produtos(termo)

            if categoria_selecionada != "Todos":
                lista = [
                    produto for produto in lista
                    if produto["categoria"] == categoria_selecionada
                ]

            atualizar_grade(lista)
        else:
            selecionar_categoria(categoria_selecionada)

    campo_pesquisa.on_submit = pesquisar

    def abrir_carrinho(e):
        lista_carrinho = ft.Column(
            spacing=15,
            scroll=ft.ScrollMode.AUTO,
        )

        total_texto = ft.Text(
            size=20,
            weight=ft.FontWeight.BOLD,
            color=AZUL,
        )

        def atualizar_dialogo():
            lista_carrinho.controls.clear()
            total = 0

            if not carrinho:
                lista_carrinho.controls.append(
                    ft.Text("Seu carrinho está vazio.")
                )

            for item in carrinho:
                subtotal = (
                    item["preco"] * item["quantidade"]
                )
                total += subtotal

                lista_carrinho.controls.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Column(
                                    [
                                        ft.Text(
                                            item["nome"],
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                        ft.Text(
                                            f"{item['quantidade']} x "
                                            f"{formatar_moeda(item['preco'])}"
                                        ),
                                        ft.Text(
                                            f"Subtotal: {formatar_moeda(subtotal)}",
                                            color=AZUL,
                                        ),
                                    ],
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color="#D32F2F",
                                    tooltip="Remover",
                                    on_click=lambda e, p=item: remover_item(p),
                                ),
                            ]
                        ),
                        padding=10,
                        border=ft.Border.all(
                            1,
                            "#E1E6ED",
                        ),
                        border_radius=10,
                    )
                )

            total_texto.value = (
                f"Total: {formatar_moeda(total)}"
            )
            page.update()

        def remover_item(produto):
            carrinho.remove(produto)
            atualizar_contador()
            atualizar_dialogo()

        def finalizar_compra(e):
            if not carrinho:
                page.snack_bar = ft.SnackBar(
                    content=ft.Text("Adicione produtos ao carrinho primeiro."),
                    bgcolor="#D32F2F",
                )
                page.snack_bar.open = True
                page.update()
                return

            page.pop_dialog()
            abrir_checkout()

        def abrir_checkout():
            total_pedido = sum(
                item["preco"] * item["quantidade"] for item in carrinho
            )

            nome_cliente = ft.TextField(
                label="Nome completo",
                value=perfil_cliente.get("nome", ""),
                prefix_icon=ft.Icons.PERSON,
            )
            email_cliente = ft.TextField(
                label="E-mail",
                value=perfil_cliente.get("email", ""),
                prefix_icon=ft.Icons.EMAIL,
            )
            telefone_cliente = ft.TextField(
                label="Telefone",
                value=perfil_cliente.get("telefone", ""),
                prefix_icon=ft.Icons.PHONE,
            )
            cep_entrega = ft.TextField(
                label="CEP",
                value=perfil_cliente.get("cep", "") or "".join(c for c in (campo_cep.value or "") if c.isdigit()),
                max_length=8,
                prefix_icon=ft.Icons.LOCATION_ON,
            )
            endereco_entrega = ft.TextField(
                label="Endereço de entrega",
                value=texto_endereco.value if texto_endereco.value and
                "Consulte" not in texto_endereco.value and
                "Falha" not in texto_endereco.value and
                "não encontrado" not in texto_endereco.value else "",
                multiline=True,
                min_lines=2,
                prefix_icon=ft.Icons.HOME,
            )
            forma_pagamento = ft.Dropdown(
                label="Forma de pagamento (simulação)",
                value="Pix",
                options=[
                    ft.DropdownOption(key="Pix", text="Pix"),
                    ft.DropdownOption(key="Cartão de crédito", text="Cartão de crédito"),
                    ft.DropdownOption(key="Boleto", text="Boleto"),
                ],
            )

            resumo = ft.Column(spacing=8)
            for item in carrinho:
                resumo.controls.append(
                    ft.Row(
                        [
                            ft.Text(
                                f'{item["nome"]}  × {item["quantidade"]}',
                                expand=True,
                            ),
                            ft.Text(
                                formatar_moeda(item["preco"] * item["quantidade"]),
                                weight=ft.FontWeight.BOLD,
                            ),
                        ]
                    )
                )
            resumo.controls.append(ft.Divider())
            resumo.controls.append(
                ft.Text(
                    f"Total do pedido: {formatar_moeda(total_pedido)}",
                    size=21,
                    color=LARANJA,
                    weight=ft.FontWeight.BOLD,
                )
            )

            def confirmar_pedido(ev):
                nome = (nome_cliente.value or "").strip()
                email = (email_cliente.value or "").strip()
                telefone = (telefone_cliente.value or "").strip()
                cep = "".join(c for c in (cep_entrega.value or "") if c.isdigit())
                endereco = (endereco_entrega.value or "").strip()
                pagamento = forma_pagamento.value or "Pix"

                if not nome or not email or len(cep) != 8 or not endereco:
                    page.snack_bar = ft.SnackBar(
                        content=ft.Text(
                            "Preencha nome, e-mail, CEP com 8 dígitos e endereço de entrega."
                        ),
                        bgcolor="#D32F2F",
                    )
                    page.snack_bar.open = True
                    page.update()
                    return

                codigo_pedido = "VT-" + uuid.uuid4().hex[:8].upper()
                data_pedido = datetime.now().strftime("%d/%m/%Y %H:%M")

                try:
                    with conectar() as conexao:
                        cursor = conexao.execute(
                            """
                            INSERT INTO pedidos (
                                codigo, cliente_nome, cliente_email,
                                cliente_telefone, cep, endereco_entrega,
                                forma_pagamento, total, status, data_pedido
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                codigo_pedido, nome, email, telefone, cep,
                                endereco, pagamento, total_pedido,
                                "Pedido confirmado", data_pedido,
                            ),
                        )
                        pedido_id = cursor.lastrowid

                        for item in carrinho:
                            conexao.execute(
                                """
                                INSERT INTO itens_pedido (
                                    pedido_id, produto_id, produto_nome,
                                    quantidade, preco_unitario, subtotal
                                ) VALUES (?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    pedido_id, item["id"], item["nome"],
                                    item["quantidade"], item["preco"],
                                    item["preco"] * item["quantidade"],
                                ),
                            )
                except sqlite3.Error as erro:
                    page.snack_bar = ft.SnackBar(
                        content=ft.Text(f"Não foi possível salvar o pedido: {erro}"),
                        bgcolor="#D32F2F",
                    )
                    page.snack_bar.open = True
                    page.update()
                    return

                perfil_cliente.update(
                    {"nome": nome, "email": email, "telefone": telefone, "cep": cep}
                )
                salvar_json(ARQUIVO_PERFIL, perfil_cliente)

                carrinho.clear()
                atualizar_contador()
                page.pop_dialog()

                confirmacao = ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Pedido confirmado! 🎉"),
                    content=ft.Container(
                        content=ft.Column(
                            [
                                ft.Icon(ft.Icons.CHECK_CIRCLE, color="#2E7D32", size=55),
                                ft.Text(
                                    "Obrigado por comprar na VTechStore!",
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                                ft.Text(f"Número do pedido: {codigo_pedido}", color=AZUL),
                                ft.Text(f"Total: {formatar_moeda(total_pedido)}", size=20, color=LARANJA),
                                ft.Text(f"Pagamento selecionado: {pagamento} (simulado)"),
                                ft.Text("Seu pedido foi registrado no histórico da loja."),
                            ],
                            tight=True,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=12,
                        ),
                        width=420,
                    ),
                    actions=[
                        ft.Button(
                            "Voltar à loja",
                            bgcolor=AZUL,
                            color=BRANCO,
                            on_click=lambda ev: page.pop_dialog(),
                        ),
                    ],
                )
                page.show_dialog(confirmacao)

            checkout_dialogo = ft.AlertDialog(
                modal=True,
                title=ft.Text("Finalizar pedido"),
                content=ft.Container(
                    content=ft.Column(
                        [
                            ft.Text("Confira seus produtos", size=17, weight=ft.FontWeight.BOLD),
                            resumo,
                            ft.Divider(),
                            ft.Text("Dados para entrega", size=17, weight=ft.FontWeight.BOLD),
                            nome_cliente,
                            email_cliente,
                            telefone_cliente,
                            cep_entrega,
                            endereco_entrega,
                            forma_pagamento,
                            ft.Text(
                                "Pagamento e compra são apenas uma simulação acadêmica.",
                                size=11,
                                color="#777777",
                            ),
                        ],
                        tight=True,
                        spacing=12,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    width=520,
                    height=570,
                ),
                actions=[
                    ft.TextButton(
                        "Voltar ao carrinho",
                        on_click=lambda ev: page.pop_dialog(),
                    ),
                    ft.Button(
                        "Confirmar pedido",
                        bgcolor=LARANJA,
                        color=BRANCO,
                        on_click=confirmar_pedido,
                    ),
                ],
                actions_alignment=ft.MainAxisAlignment.END,
            )
            page.show_dialog(checkout_dialogo)

        atualizar_dialogo()

        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Meu carrinho"),
            content=ft.Container(
                content=ft.Column(
                    [
                        lista_carrinho,
                        total_texto,
                    ],
                    tight=True,
                    spacing=20,
                ),
                width=450,
                height=400,
            ),
            actions=[
                ft.TextButton(
                    "Continuar comprando",
                    on_click=lambda e: page.pop_dialog(),
                ),
                ft.Button(
                    "Finalizar compra",
                    bgcolor=LARANJA,
                    color=BRANCO,
                    on_click=finalizar_compra,
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )

        page.show_dialog(dialogo)

    cabecalho = criar_cabecalho(
        campo_pesquisa,
        contador_carrinho,
        abrir_carrinho,
        campo_cep,
        consultar_cep,
        texto_endereco,
        abrir_perfil,
        abrir_favoritos,
    )

    barra_categorias = ft.Container(
        content=ft.Row(
            [
                ft.TextButton(
                    "Todos os produtos",
                    style=ft.ButtonStyle(color=BRANCO),
                    on_click=explorar_produtos,
                ),
                *[
                    ft.TextButton(
                        categoria,
                        style=ft.ButtonStyle(color=BRANCO),
                        on_click=lambda e, c=categoria: selecionar_categoria(c),
                    )
                    for categoria in CATEGORIAS
                ],
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        ),
        bgcolor="#063E6D",
        padding=10,
    )

    banner = ft.Container(
        content=ft.Column(
            [
                ft.Image(
                    src="images/banner_vtechstore.png",
                    width=1480,
                    height=490,
                    fit=ft.BoxFit.CONTAIN,
                ),
                ft.Text(
                    "Confira abaixo nossos produtos",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=TEXTO,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=8,
            tight=True,
        ),
        bgcolor=BRANCO,
        padding=ft.Padding.symmetric(horizontal=12, vertical=12),
        border_radius=18,
        margin=ft.Margin.symmetric(horizontal=22, vertical=20),
        shadow=ft.BoxShadow(
            blur_radius=18,
            color="#1A07518D",
            offset=ft.Offset(0, 5),
        ),
    )

    departamentos = ft.ResponsiveRow(
        columns=12,
        spacing=15,
        run_spacing=15,
    )

    for categoria in CATEGORIAS:
        imagem = IMAGENS_CATEGORIAS[categoria]

        departamentos.controls.append(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Image(
                            src=imagem,
                            width=220,
                            height=130,
                            fit=ft.BoxFit.CONTAIN,
                        ),
                        ft.Text(
                            categoria,
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO,
                            text_align=ft.TextAlign.CENTER,
                        ),
                        ft.Text(
                            "Explorar produtos",
                            size=12,
                            color=LARANJA,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                bgcolor=BRANCO,
                padding=18,
                border_radius=15,
                border=ft.Border.all(1, "#E5EAF0"),
                shadow=ft.BoxShadow(
                    blur_radius=10,
                    color="#12000000",
                    offset=ft.Offset(0, 3),
                ),
                col={
                    "xs": 12,
                    "sm": 6,
                    "md": 4,
                    "lg": 3,
                },
                on_click=lambda e, c=categoria: selecionar_categoria(c),
            )
        )

    conteudo = ft.Column(
        [
            cabecalho,
            ft.Container(
                content=ft.Row([
                    ft.Text("Acompanhe suas compras e consulte pedidos anteriores.", size=12, color="#667085", expand=True),
                    ft.Button("Meus pedidos", icon=ft.Icons.RECEIPT_LONG, bgcolor=AZUL, color=BRANCO, on_click=abrir_historico),
                ], alignment=ft.MainAxisAlignment.END),
                padding=ft.Padding.symmetric(horizontal=22, vertical=8),
            ),
            barra_categorias,
            banner,
            ft.Container(
                key="secao_produtos",
                content=ft.Column(
                    [
                        ft.Text(
                            "Explore por departamento",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=TEXTO,
                        ),
                        departamentos,
                        ft.Row(
                            [
                                texto_resultado,
                                ft.Container(expand=True),
                                ft.Text(
                                    "Ofertas especiais",
                                    color=LARANJA,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ]
                        ),
                        grade_produtos,
                    ],
                    spacing=20,
                ),
                padding=20,
            ),
            ft.Container(
                content=ft.Text(
                    "VTechStore | Tecnologia que conecta",
                    color=BRANCO,
                    text_align=ft.TextAlign.CENTER,
                ),
                bgcolor="#063E6D",
                padding=20,
            ),
        ],
        spacing=0,
    )

    page.add(conteudo)
    atualizar_grade(produtos)


ft.run(main, assets_dir="assets")
