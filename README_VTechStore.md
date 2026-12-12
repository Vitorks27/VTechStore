# VTechStore

**Tecnologia que conecta**

O VTechStore é uma aplicação desktop de uma loja virtual de produtos de tecnologia, desenvolvida como projeto acadêmico do curso de Análise e Desenvolvimento de Sistemas. O sistema reúne uma interface gráfica intuitiva e funcionalidades básicas de comércio eletrônico.

## Funcionalidades

- Exibição de produtos em cards, com preço, avaliação e informações principais.
- Busca de produtos por nome.
- Filtro por categoria.
- Visualização de detalhes dos produtos.
- Adição e gerenciamento de itens no carrinho.
- Simulação de finalização de compra.
- Cadastro e consulta de pedidos no histórico.
- Perfil do cliente com dados salvos localmente.
- Consulta de endereço por CEP usando a API ViaCEP.
- Lista de produtos favoritos.
- Armazenamento dos produtos e pedidos em banco de dados SQLite.
- Salvamento de informações de perfil e favoritos em arquivos JSON.

## Tecnologias utilizadas

- **Python** — linguagem de programação.
- **Flet** — desenvolvimento da interface gráfica.
- **SQLite** — armazenamento de produtos e pedidos.
- **JSON** — armazenamento local de dados do perfil e favoritos.
- **ViaCEP** — consulta de endereço a partir do CEP.

## Organização do projeto

```text
VTechStore/
├── main.py
├── database/
│   ├── __init__.py
│   ├── conexao.py
│   ├── produtos.py
│   └── vtechstore.db
├── components/
│   ├── __init__.py
│   ├── header.py
│   ├── card_produto.py
│   └── ...
└── assets/
    └── images/
        ├── banner_vtechstore.png
        ├── hardware.png
        ├── computadores.png
        ├── perifericos.png
        ├── games.png
        ├── redes.png
        ├── acessorios.png
        └── audio.png
```

> A estrutura acima apresenta os principais arquivos e pastas do projeto. Outros componentes podem estar presentes na pasta `components`.

## Requisitos

- Python instalado.
- Flet instalado no ambiente Python do projeto.
- VS Code ou outro editor/IDE compatível (opcional).

## Como executar

1. Baixe ou clone o repositório do VTechStore.
2. Abra a pasta do projeto no VS Code ou em outro editor.
3. Crie e ative um ambiente virtual Python, se desejar.
4. Instale o Flet no ambiente utilizado:

   ```bash
   pip install flet
   ```

5. Execute o arquivo principal:

   ```bash
   python main.py
   ```

O aplicativo será iniciado em uma janela desktop.

## Observações

- O projeto foi desenvolvido para fins acadêmicos e de demonstração.
- A finalização de compra é simulada; não há integração com gateway de pagamento.
- A consulta de CEP depende de conexão com a internet e do serviço ViaCEP.
- Os dados locais do aplicativo são armazenados no banco SQLite e em arquivos JSON, conforme a funcionalidade.

## Autor

Projeto desenvolvido por **Vitor Kennedy dos Santos Silva**.

**Instituição:** Instituto Federal do Amapá (IFAP)  
**Campus:** Laranjal do Jari  
**Curso:** Análise e Desenvolvimento de Sistemas
