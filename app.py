
# ============================================
# AGÊNCIA DE PASSEIOS MARAGOGI
# ============================================

import os
import random

from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs


# ============================================
# 1. CONFIGURAÇÕES
# ============================================

PASTA = os.path.dirname(os.path.abspath(__file__))
PORTA = 8000
LIMITE_POR_PASSEIO = 20


# ============================================
# 2. CADASTRO DOS PASSEIOS
# ============================================

PASSEIOS = {

    # Piscinas naturais
    "catamara": {"nome": "Catamarã às Galés", "preco": 120.00},
    "lancha": {"nome": "Lancha às Taocas", "preco": 150.00},
    "jangada": {"nome": "Jangada em Barra Grande", "preco": 90.00},

    # Praias
    "ilha": {"nome": "Praia de Antunes", "preco": 70.00},
    "praia": {"nome": "Ponta de Mangue", "preco": 65.00},
    "buggy": {"nome": "Buggy pelo litoral", "preco": 140.00},

    # Aventura
    "trilha": {"nome": "Trilha na Mata Atlântica", "preco": 60.00},
    "tirolesa": {"nome": "Tirolesa na Mata", "preco": 95.00},
    "caiaque": {"nome": "Caiaque no rio", "preco": 70.00},

    # Esportes aquáticos
    "snorkel": {"nome": "Snorkel nas Galés", "preco": 55.00},
    "mergulho": {"nome": "Mergulho de batismo", "preco": 280.00},
    "sup": {"nome": "Stand Up Paddle", "preco": 80.00},

    # Cultura e sabores
    "artesanato": {"nome": "Feira de artesanato", "preco": 40.00},
    "almoco": {"nome": "Almoço pé na areia", "preco": 79.90},
    "centro": {"nome": "Roteiro histórico", "preco": 50.00},
}


# ============================================
# 3. OPÇÕES DE TRANSPORTE
# ============================================

OPCOES = {
    "hotel": "Busca no hotel",
    "orla": "Encontro na orla",
}


# ============================================
# 4. TIPOS DE IMAGEM
# ============================================

TIPOS_IMAGEM = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


# ============================================
# 5. FUNÇÕES DE APOIO
# ============================================

def ler_arquivo(nome):
    """Lê um arquivo da pasta do projeto."""

    caminho = os.path.join(PASTA, nome)

    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


def moeda(valor):
    """Formata valores em reais."""

    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",")
    texto = texto.replace("X", ".")

    return f"R$ {texto}"


def campo(dados, nome):
    """Obtém um campo enviado pelo formulário."""

    return dados.get(nome, [""])[0]


def ler_pessoas(texto, nome):
    """Valida a quantidade de pessoas."""

    texto = texto.strip()

    if texto == "":
        return 0, None

    try:
        qtd = int(texto)

    except ValueError:
        return 0, f"Em {nome}, o número de pessoas deve ser inteiro."

    if qtd < 0:
        return 0, f"Em {nome}, o número não pode ser negativo."

    if qtd > LIMITE_POR_PASSEIO:
        erro = f"O limite é {LIMITE_POR_PASSEIO} pessoas em {nome}."
        return 0, erro

    return qtd, None


# ============================================
# 6. LEITURA DO FORMULÁRIO
# ============================================

def ler_formulario(dados):
    """Organiza os dados enviados pelo navegador."""

    form = {
        "nome": campo(dados, "nome").strip(),
        "transporte": campo(dados, "transporte"),
        "quantidades": {},
    }

    for codigo in PASSEIOS:

        texto = campo(dados, "qtd_" + codigo).strip()

        if texto == "":
            texto = "0"

        form["quantidades"][codigo] = texto

    return form


# ============================================
# 7. CÁLCULO DA RESERVA
# ============================================

def calcular_reserva(form):
    """Calcula os preços e subtotais dos passeios."""

    itens = []
    erros = []
    total = 0

    for codigo, passeio in PASSEIOS.items():

        texto = form["quantidades"][codigo]

        qtd, erro = ler_pessoas(texto, passeio["nome"])

        if erro:
            erros.append(erro)
            continue

        if qtd == 0:
            continue

        subtotal = qtd * passeio["preco"]

        total += subtotal

        itens.append({
            "nome": passeio["nome"],
            "qtd": qtd,
            "preco": passeio["preco"],
            "subtotal": subtotal,
        })

    return itens, round(total, 2), erros


# ============================================
# 8. VALIDAÇÃO DO CLIENTE
# ============================================

def validar_cliente(form):
    """Confere os dados do cliente."""

    erros = []

    if form["nome"] == "":
        erros.append("Informe seu nome para confirmar a reserva.")

    elif len(form["nome"]) > 40:
        erros.append("O nome pode ter no máximo 40 caracteres.")

    if form["transporte"] not in OPCOES:
        erros.append(
            "Escolha busca no hotel ou encontro na orla."
        )

    return erros


# ============================================
# 9. MONTAGEM DAS MENSAGENS
# ============================================

def montar_mensagens(lista):
    """Transforma mensagens em parágrafos HTML."""

    html = ""

    for tipo, texto in lista:

        html += (
            f'<p class="mensagem {tipo}">'
            f'{escape(texto)}</p>\n'
        )

    return html


# ============================================
# 10. RESUMO DA RESERVA
# ============================================

def montar_resumo(itens, total):
    """Cria a tabela de resumo dos passeios."""

    if not itens:
        return '<p class="vazio">Nenhum passeio escolhido.</p>'

    linhas = ""

    for item in itens:

        linhas += (
            f"<tr><td>{escape(item['nome'])}</td>"
            f"<td>{item['qtd']}</td>"
            f"<td>{moeda(item['preco'])}</td>"
            f"<td>{moeda(item['subtotal'])}</td></tr>\n"
        )

    return f"""
    <table class="tabela-reserva">

        <thead>
            <tr>
                <th>Passeio</th>
                <th>Pessoas</th>
                <th>Preço</th>
                <th>Subtotal</th>
            </tr>
        </thead>

        <tbody>
            {linhas}
        </tbody>

        <tfoot>
            <tr>
                <td colspan="3">Total da reserva</td>
                <td>{moeda(total)}</td>
            </tr>
        </tfoot>

    </table>
    """


# ============================================
# 11. CONFIRMAÇÃO DA RESERVA
# ============================================

def montar_confirmacao(form, total):
    """Cria a confirmação da reserva simulada."""

    numero = random.randint(100, 999)

    nome = escape(form["nome"])
    forma = OPCOES[form["transporte"]]

    return f"""
    <div class="confirmacao">

        <h3>Reserva simulada nº {numero} confirmada!</h3>

        <p>Obrigado, {nome}.</p>

        <p>Transporte escolhido: {forma}.</p>

        <p>
            Valor total:
            <strong>{moeda(total)}</strong>
        </p>

        <p>
            Separe o protetor solar:
            o horário de saída segue a maré.
        </p>

        <p class="nota">
            Simulação escolar: nenhuma vaga foi reservada,
            nenhum pagamento foi feito e nenhum dado foi salvo.
        </p>

    </div>
    """


# ============================================
# 12. MONTAGEM DA PÁGINA
# ============================================

def montar_pagina(form, acao):
    """Monta a página HTML com os dados da reserva."""

    itens, total, erros = calcular_reserva(form)

    resumo = montar_resumo(itens, total)

    mensagens = []
    confirmacao = ""

    if acao == "inicio":

        mensagens.append((
            "info",
            "Informe as pessoas de cada passeio "
            "e clique em Atualizar resumo."
        ))

    elif erros:

        for erro in erros:
            mensagens.append(("erro", erro))

        resumo = (
            '<p class="vazio">'
            'Corrija o número de pessoas para ver o total.'
            '</p>'
        )

    elif not itens:

        mensagens.append((
            "alerta",
            "Sua reserva está vazia. Escolha pelo menos um passeio."
        ))

    elif acao == "confirmar":

        erros_cliente = validar_cliente(form)

        for erro in erros_cliente:
            mensagens.append(("erro", erro))

        if not erros_cliente:

            mensagens.append((
                "ok",
                "Reserva simulada confirmada."
            ))

            confirmacao = montar_confirmacao(form, total)

    else:

        mensagens.append((
            "ok",
            "Resumo atualizado. Para finalizar, "
            "informe seu nome e confirme."
        ))

    # Calcula o número total de vagas

    vagas = 0

    for item in itens:
        vagas += item["qtd"]

    # Lê o HTML

    pagina = ler_arquivo("index.html")

    # Substitui preços e quantidades

    for codigo, passeio in PASSEIOS.items():

        marca = codigo.upper()

        preco = moeda(passeio["preco"])

        qtd = escape(form["quantidades"][codigo])

        pagina = pagina.replace(
            "{{PRECO_" + marca + "}}",
            preco
        )

        pagina = pagina.replace(
            "{{QTD_" + marca + "}}",
            qtd
        )

    # Opções de transporte

    hotel = ""
    orla = ""

    if form["transporte"] == "hotel":
        hotel = "checked"

    elif form["transporte"] == "orla":
        orla = "checked"

    # Substituições finais do HTML

    pagina = pagina.replace("{{VAGAS}}", str(vagas))

    pagina = pagina.replace(
        "{{NOME}}",
        escape(form["nome"])
    )

    pagina = pagina.replace("{{MARCAR_HOTEL}}", hotel)

    pagina = pagina.replace("{{MARCAR_ORLA}}", orla)

    pagina = pagina.replace(
        "{{MENSAGENS}}",
        montar_mensagens(mensagens)
    )

    pagina = pagina.replace("{{RESUMO}}", resumo)

    pagina = pagina.replace("{{CONFIRMACAO}}", confirmacao)

    return pagina


# ============================================
# 13. SERVIDOR WEB
# ============================================

class Atendente(BaseHTTPRequestHandler):
    """Atende às requisições do navegador."""

    # ----------------------------------------
    # Página inicial e arquivos estáticos
    # ----------------------------------------

    def do_GET(self):

        caminho = self.path.split("?")[0]

        if caminho == "/":

            form = ler_formulario({})

            pagina = montar_pagina(form, "inicio")

            self.responder(200, "text/html", pagina)

        elif caminho == "/style.css":

            css = ler_arquivo("style.css")

            self.responder(200, "text/css", css)

        elif caminho.startswith("/imagens/"):

            self.enviar_imagem(caminho)

        else:

            self.responder(
                404,
                "text/plain",
                "Não encontrado"
            )

    # ----------------------------------------
    # Recebimento do formulário
    # ----------------------------------------

    def do_POST(self):

        tamanho = int(self.headers.get("Content-Length", 0))

        corpo = self.rfile.read(tamanho).decode("utf-8")

        dados = parse_qs(corpo, keep_blank_values=True)

        form = ler_formulario(dados)

        acao = campo(dados, "acao")

        pagina = montar_pagina(form, acao)

        self.responder(200, "text/html", pagina)

    # ----------------------------------------
    # Envio das imagens
    # ----------------------------------------

    def enviar_imagem(self, caminho):

        nome = os.path.basename(caminho)

        extensao = os.path.splitext(nome)[1].lower()

        arquivo = os.path.join(
            PASTA,
            "imagens",
            nome
        )

        if extensao not in TIPOS_IMAGEM:

            self.responder(
                404,
                "text/plain",
                "Não encontrado"
            )

        elif not os.path.isfile(arquivo):

            self.responder(
                404,
                "text/plain",
                "Não encontrado"
            )

        else:

            with open(arquivo, "rb") as imagem:

                conteudo = imagem.read()

            self.responder(
                200,
                TIPOS_IMAGEM[extensao],
                conteudo
            )

    # ----------------------------------------
    # Resposta do servidor
    # ----------------------------------------

    def responder(self, codigo, tipo, conteudo):

        if isinstance(conteudo, str):

            conteudo = conteudo.encode("utf-8")

            tipo = tipo + "; charset=utf-8"

        self.send_response(codigo)

        self.send_header("Content-Type", tipo)

        self.send_header("Content-Length", str(len(conteudo)))

        self.end_headers()

        self.wfile.write(conteudo)


# ============================================
# 14. CONFERÊNCIA DOS PASSEIOS
# ============================================

def mostrar_cadastro():
    """Lista os passeios e confere os campos do HTML."""

    html = ler_arquivo("index.html")

    print("\n===================================")
    print(" PASSEIOS CADASTRADOS")
    print("===================================\n")

    for codigo, passeio in PASSEIOS.items():

        print(
            f"{passeio['nome']:<30} "
            f"{moeda(passeio['preco'])}"
        )

        if f'name="qtd_{codigo}"' not in html:

            print(
                f"ATENÇÃO: falta o campo qtd_{codigo} no HTML"
            )


# ============================================
# 15. INICIALIZAÇÃO DO SERVIDOR
# ============================================

def iniciar_servidor():

    mostrar_cadastro()

    servidor = ThreadingHTTPServer(
        ("127.0.0.1", PORTA),
        Atendente
    )

    print("\n===================================")

    print(
        f"Agência de Passeios Maragogi rodando em "
        f"http://127.0.0.1:{PORTA}"
    )

    print("Para parar o servidor, aperte Ctrl + C")

    print("===================================\n")

    try:

        servidor.serve_forever()

    except KeyboardInterrupt:

        print("\nServidor encerrado.")

    finally:

        servidor.server_close()


# ============================================
# 16. EXECUTAR O PROGRAMA
# ============================================

if __name__ == "__main__":

    iniciar_servidor()
