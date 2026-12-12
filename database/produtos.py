
from database.conexao import conectar

def cadastrar_produto(nome, preco, preco_antigo, desconto, icone, categoria, avaliacao):
    with conectar() as conexao:
        conexao.execute("""
            INSERT INTO produtos (
                nome, preco, preco_antigo, desconto, icone, categoria, avaliacao
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nome, preco, preco_antigo, desconto, icone, categoria, avaliacao))

def listar_produtos():
    with conectar() as conexao:
        produtos = conexao.execute("""
            SELECT * FROM produtos
            ORDER BY id
        """).fetchall()

    return [dict(produto) for produto in produtos]

def buscar_produtos(termo):
    with conectar() as conexao:
        produtos = conexao.execute("""
            SELECT * FROM produtos
            WHERE nome LIKE ? OR categoria LIKE ?
            ORDER BY id
        """, (f"%{termo}%", f"%{termo}%")).fetchall()

    return [dict(produto) for produto in produtos]

def filtrar_categoria(categoria):
    with conectar() as conexao:
        produtos = conexao.execute("""
            SELECT * FROM produtos
            WHERE categoria = ?
            ORDER BY id
        """, (categoria,)).fetchall()

    return [dict(produto) for produto in produtos]

def inicializar_produtos():
    produtos_iniciais = [
        ("Placa de Vídeo RTX 4060 8GB", 2379.99, 2899.99, "-18%", "MEMORY", "Hardware", "4.8"),
        ("Processador Intel Core i5", 1099.99, 1299.99, "-15%", "MEMORY", "Hardware", "4.9"),
        ("SSD NVMe 1TB", 419.99, 529.99, "-20%", "STORAGE", "Hardware", "4.8"),
        ("Headset Gamer RGB", 524.99, 699.99, "-25%", "HEADSET", "Periféricos", "4.9"),
        ("Teclado Mecânico RGB", 299.99, 399.99, "-25%", "KEYBOARD", "Periféricos", "4.7"),
        ("Mouse Gamer 16000 DPI", 149.99, 199.99, "-25%", "MOUSE", "Periféricos", "4.8"),
        ("Monitor Gamer 27 Polegadas", 1199.99, 1499.99, "-20%", "MONITOR", "Computadores", "4.9"),
        ("Notebook Gamer", 4599.99, 5299.99, "-13%", "LAPTOP", "Computadores", "4.8"),
        ("Memória RAM 16GB DDR4", 249.99, 299.99, "-17%", "MEMORY", "Hardware", "4.7"),
        ("Placa Mãe B550", 699.99, 849.99, "-18%", "MEMORY", "Hardware", "4.8"),
        ("Fonte 650W 80 Plus", 399.99, 499.99, "-20%", "POWER", "Hardware", "4.7"),
        ("Gabinete Gamer RGB", 349.99, 449.99, "-22%", "COMPUTER", "Hardware", "4.8"),
        ("Webcam Full HD", 179.99, 229.99, "-22%", "CAMERA", "Acessórios", "4.6"),
        ("Controle Gamer Wireless", 249.99, 329.99, "-24%", "GAMEPAD", "Games", "4.8"),
        ("Console Portátil Gamer", 1899.99, 2199.99, "-14%", "GAMEPAD", "Games", "4.9"),
        ("Roteador Wi-Fi 6", 349.99, 449.99, "-22%", "ROUTER", "Redes", "4.7"),
        ("Cabo de Rede 10 Metros", 39.99, 59.99, "-33%", "CABLE", "Redes", "4.6"),
        ("Adaptador USB-C", 59.99, 89.99, "-33%", "USB", "Acessórios", "4.7"),
        ("Microfone Gamer USB", 299.99, 379.99, "-21%", "MIC", "Áudio", "4.8"),
        ("Caixa de Som Bluetooth", 199.99, 259.99, "-23%", "SPEAKER", "Áudio", "4.7"),
        ("SSD SATA 480GB", 229.99, 299.99, "-23%", "STORAGE", "Hardware", "4.8"),
        ("HD Externo 2TB", 399.99, 499.99, "-20%", "HARD_DRIVE", "Acessórios", "4.7"),
        ("Mousepad Gamer RGB", 99.99, 149.99, "-33%", "MOUSE", "Periféricos", "4.6"),
        ("Cadeira Gamer Ergonômica", 899.99, 1199.99, "-25%", "CHAIR", "Acessórios", "4.9"),
        ("Impressora Multifuncional", 699.99, 899.99, "-22%", "PRINTER", "Acessórios", "4.7"),
        ("Switch de Rede 8 Portas", 149.99, 199.99, "-25%", "NETWORK", "Redes", "4.6"),
        ("Placa de Vídeo RTX 4070", 3999.99, 4599.99, "-13%", "MEMORY", "Hardware", "4.9"),
        ("Processador Ryzen 7", 1799.99, 2099.99, "-14%", "MEMORY", "Hardware", "4.9"),
        ("Memória RAM 32GB DDR5", 599.99, 749.99, "-20%", "MEMORY", "Hardware", "4.8"),
        ("Monitor UltraWide 34 Polegadas", 2299.99, 2799.99, "-18%", "MONITOR", "Computadores", "4.9"),
        ("Notebook Ultrafino", 3299.99, 3799.99, "-13%", "LAPTOP", "Computadores", "4.8"),
        ("Teclado Sem Fio", 129.99, 179.99, "-28%", "KEYBOARD", "Periféricos", "4.6"),
        ("Fone Bluetooth", 159.99, 219.99, "-27%", "HEADSET", "Áudio", "4.7"),
        ("Microfone Condensador", 449.99, 549.99, "-18%", "MIC", "Áudio", "4.8")
    ]

    with conectar() as conexao:
        for produto in produtos_iniciais:
            existe = conexao.execute(
                "SELECT id FROM produtos WHERE nome = ?",
                (produto[0],)
            ).fetchone()

            if not existe:
                conexao.execute("""
                    INSERT INTO produtos (
                        nome, preco, preco_antigo, desconto, icone, categoria, avaliacao
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, produto)
