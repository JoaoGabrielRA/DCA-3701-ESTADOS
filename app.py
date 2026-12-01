"""Espaço de estados: alocação de polos, observador e seguidor — app Streamlit.

Controlabilidade, observabilidade e projeto por Ackermann, com a conta inteira, passo a passo.
Autor: João Gabriel R. de Azevedo · DCA-3701 · UFRN
"""

import json
from pathlib import Path

import streamlit as st

from espaco_estados.autoria import AUTOR, DISCIPLINA, INICIAIS
from espaco_estados.espaco.analise import estabilidade
from espaco_estados.espaco.dominio import dominio_de
from espaco_estados.espaco.projeto import projetar
from espaco_estados.espaco.sistema import montar_sistema
from espaco_estados.formatacao.latex import razao_latex
from espaco_estados.formatacao.matriz import lista_de_polos_latex, matriz_latex
from espaco_estados.interface import graficos as G
from espaco_estados.interface.exercicios import EXERCICIOS
from espaco_estados.interface.formulario import (
    CAMPOS,
    DOMINIOS_DO_FORMULARIO,
    FONTES,
    FORMAS_DO_FORMULARIO,
    OBJETIVOS_DO_FORMULARIO,
    VALORES_PADRAO,
    campos_de_polos,
    campos_do_endereco,
    interpretar_formulario,
)
from espaco_estados.interface.passos import PASSOS
from espaco_estados.interface.render_html import gerar_html
from espaco_estados.interface.render_streamlit import renderizar
from espaco_estados.interface.resultado import documento_da_questao, montar_documento, titulo_do_arquivo
from espaco_estados.nucleo.entrada import interpretar_matriz, interpretar_polinomio
from espaco_estados.nucleo.polos import interpretar_polos

ASSETS = Path(__file__).parent / "assets"
OPCOES = {
    "dominio": DOMINIOS_DO_FORMULARIO,
    "fonte": FONTES,
    "forma": FORMAS_DO_FORMULARIO,
    "objetivo": OBJETIVOS_DO_FORMULARIO,
}
ROTULOS_DOS_CAMPOS_DE_POLOS = {
    "polosK": "Polos de malha fechada desejados",
    "polosL": "Polos do observador desejados",
    "polosSeguidor": "Polos do seguidor (n + 1 polos)",
}
TITULO = "Espaço de estados: alocação de polos, observador e seguidor"

st.set_page_config(page_title="Espaço de estados", page_icon="🎛️", layout="wide")

st.markdown(
    """
    <style>
      .block-container { padding-top: 1.6rem; max-width: 1180px; }
      .etiqueta { color: #1f4fa3; font-weight: 600; letter-spacing: .04em; font-size: .82rem;
                  text-transform: uppercase; margin-bottom: .2rem; }
      .assinatura { display: flex; align-items: center; gap: .7rem; margin-top: .6rem; }
      .assinatura-inicial { width: 2.4rem; height: 2.4rem; border-radius: 50%; background: #2b6cd9; color: #fff;
                            display: flex; align-items: center; justify-content: center; font-weight: 700; }
      .assinatura-nome { font-weight: 600; line-height: 1.1; }
      .assinatura-papel { color: #6b7885; font-size: .85rem; }
      .rodape { color: #6b7885; font-size: .85rem; text-align: center; margin-top: 2rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


# Estado ----------------------------------------------------------------------

def _valor_valido(nome, valor):
    opcoes = OPCOES.get(nome)
    return valor if opcoes is None or valor in opcoes else VALORES_PADRAO[nome]


def iniciar_estado():
    if "iniciado" in st.session_state:
        # Mantém o valor de campos que ficaram ocultos nesta execução.
        for nome in CAMPOS:
            st.session_state[nome] = st.session_state[nome]
        return
    parametros = st.query_params
    veio_do_endereco = any(nome in parametros for nome in CAMPOS)
    primeiro = EXERCICIOS[0]
    iniciais = VALORES_PADRAO if veio_do_endereco else {**VALORES_PADRAO, **primeiro["questoes"][0]}
    for nome in CAMPOS:
        st.session_state[nome] = _valor_valido(nome, parametros.get(nome, iniciais[nome]))
    st.session_state.questao = None if veio_do_endereco else {
        **primeiro["questoes"][0], "exercicio": primeiro["nome"],
    }
    st.session_state.resultado = (
        {"valores": valores_atuais(), "questao": None} if veio_do_endereco else None
    )
    st.session_state.iniciado = True


def valores_atuais():
    return {nome: st.session_state[nome] for nome in CAMPOS}


def limpar_questao():
    st.session_state.questao = None


def aplicar_questao(exercicio, questao):
    for nome, valor in {**VALORES_PADRAO, **questao}.items():
        if nome in CAMPOS:
            st.session_state[nome] = valor
    st.session_state.questao = {**questao, "exercicio": exercicio["nome"]}


def resolver():
    valores = valores_atuais()
    st.session_state.resultado = {"valores": valores, "questao": st.session_state.questao}
    st.query_params.from_dict(campos_do_endereco(valores))


@st.cache_data(show_spinner=False, max_entries=64)
def projeto_em_cache(valores_json):
    leitura = interpretar_formulario(json.loads(valores_json))
    return leitura if "erro" in leitura else {"projeto": projetar(leitura["entrada"])}


# Componentes do formulário ---------------------------------------------------

def texto(nome, rotulo, **extra):
    st.text_input(rotulo, key=nome, on_change=limpar_questao, **extra)


def escolha(nome, rotulo):
    opcoes = OPCOES[nome]
    st.selectbox(rotulo, list(opcoes), format_func=opcoes.get, key=nome, on_change=limpar_questao)


def previa_da_planta():
    variavel = dominio_de(st.session_state.dominio)["variavel"]
    if st.session_state.fonte == "transferencia":
        if st.session_state.dominio == "discretizar":
            variavel = "s"  # a G informada é a contínua; a discreta só existe depois do passo da discretização
        num = interpretar_polinomio(st.session_state.numerador)
        den = interpretar_polinomio(st.session_state.denominador)
        if num is None or den is None:
            st.caption(":red[Expressão inválida]")
        else:
            st.latex(f"G({variavel}) = {razao_latex(num, den, variavel)}")
        return
    a, b, c = (interpretar_matriz(st.session_state[nome]) for nome in ("matrizA", "matrizB", "matrizC"))
    if a is None or b is None or c is None:
        st.caption(":red[Matriz inválida]")
        return
    discreto = dominio_de(st.session_state.dominio)["discreto"] and st.session_state.dominio != "discretizar"
    nome_a, nome_b = ("\\mathbf{G}", "\\mathbf{H}") if discreto else ("\\mathbf{A}", "\\mathbf{B}")
    st.latex(f"{nome_a} = {matriz_latex(a)}, \\; {nome_b} = {matriz_latex(b)}, \\; \\mathbf{{C}} = {matriz_latex(c)}")


def previa_dos_polos(nome):
    polos = interpretar_polos(st.session_state[nome])
    if polos is None:
        st.caption(":red[Lista de polos inválida]")
    else:
        st.latex(lista_de_polos_latex(polos, dominio_de(st.session_state.dominio)["variavel"]))


def miniatura():
    """Polos da planta no plano s (ou z), sem depender dos polos pedidos."""
    leitura = interpretar_formulario({**valores_atuais(), "objetivo": "analise"})
    if "erro" in leitura:
        st.caption("Prévia indisponível")
        return
    try:
        sistema = montar_sistema(leitura["entrada"])
        analise = estabilidade(sistema["a"], sistema["discreto"])
        plano = G.Plano(analise["polos"], compacto=True, discreto=sistema["discreto"])
        G.desenhar_limite_de_estabilidade(plano, sistema["discreto"])
        G.desenhar_polos_abertos(plano, analise["polos"])
        st.pyplot(plano.figura(), width="stretch")
    except (ValueError, ZeroDivisionError, ArithmeticError, IndexError):
        st.caption("Prévia indisponível")


# Cabeçalho -------------------------------------------------------------------

def cabecalho():
    marcas = st.columns([1, 1, 8], vertical_alignment="center")
    marcas[0].image(str(ASSETS / "ufrn.png"), width=90)
    marcas[1].image(str(ASSETS / "dca.gif"), width=70)
    marcas[2].markdown(
        "**Departamento de Engenharia de Computação e Automação**  \n"
        ":gray[Universidade Federal do Rio Grande do Norte]"
    )
    st.divider()

    capa, figura = st.columns([3, 2], gap="large")
    with capa:
        st.markdown('<p class="etiqueta">DCA-3701 · Projeto de Sistemas de Controle · 3ª unidade</p>',
                    unsafe_allow_html=True)
        st.title(TITULO)
        st.markdown(
            "Informe o sistema por $\\mathbf{A}$, $\\mathbf{B}$ e $\\mathbf{C}$ ou por $G(s)$, em tempo contínuo ou "
            "discreto. A página monta a forma canônica, acha o polinômio característico, testa controlabilidade e "
            "observabilidade e projeta $\\mathbf{K}$, $\\mathbf{L}$ e o seguidor de referência por Ackermann. No "
            "discreto a estabilidade passa a valer pelo círculo unitário, e um sistema contínuo pode ser "
            "discretizado com período $T$."
        )
        st.markdown(
            f'<div class="assinatura"><span class="assinatura-inicial">{INICIAIS}</span>'
            f'<span><div class="assinatura-nome">{AUTOR}</div><div class="assinatura-papel">Autor</div></span></div>',
            unsafe_allow_html=True,
        )
    with figura:
        st.caption("Polos da planta")
        miniatura()


# Questões da lista -------------------------------------------------------------

def questoes_da_lista():
    st.markdown("**Questões da lista**")
    atual = st.session_state.questao
    for exercicio in EXERCICIOS:
        quantidade = len(exercicio["questoes"])
        colunas = st.columns([1.1] + [1.3] * quantidade + [1.2], vertical_alignment="center")
        colunas[0].caption(exercicio["nome"])
        for coluna, questao in zip(colunas[1:], exercicio["questoes"]):
            ativa = bool(atual) and atual["exercicio"] == exercicio["nome"] and atual["nome"] == questao["nome"]
            coluna.button(
                questao["nome"], key=f"q-{exercicio['nome']}-{questao['nome']}",
                type="primary" if ativa else "secondary", width="stretch",
                on_click=aplicar_questao, args=(exercicio, questao),
            )

        def relatorio_da_lista(exercicio=exercicio):
            documentos = [documento_da_questao(exercicio, questao) for questao in exercicio["questoes"]]
            return gerar_html(f"{exercicio['nome']} - Espaço de estados", documentos)

        colunas[-1].download_button(
            "PDF da lista", data=relatorio_da_lista, file_name=f"{exercicio['nome']} - Espaço de estados.html",
            mime="text/html", key=f"pdf-{exercicio['nome']}", icon=":material/picture_as_pdf:", width="stretch",
            on_click="ignore",
            help=f"Resolve todas as questões do {exercicio['nome']} num relatório; abra o arquivo e use "
                 "Imprimir → Salvar como PDF.",
        )


# Formulário ------------------------------------------------------------------

def formulario():
    sistema, projeto = st.columns(2, gap="medium")

    with sistema, st.container(border=True):
        st.markdown("##### Sistema")
        escolha("dominio", "Domínio")
        if st.session_state.dominio == "discretizar":
            texto("periodo", "Período de amostragem T (s)")
        escolha("fonte", "Informar por")
        if st.session_state.fonte == "matrizes":
            texto("matrizA", "Matriz A (linhas separadas por ;)")
            a, b = st.columns(2)
            with a:
                texto("matrizB", "Matriz B (coluna)")
            with b:
                texto("matrizC", "Matriz C (linha)")
        else:
            a, b = st.columns(2)
            with a:
                texto("numerador", "Numerador de G(s)")
            with b:
                texto("denominador", "Denominador de G(s)")
            escolha("forma", "Representação")
        previa_da_planta()

    with projeto, st.container(border=True):
        st.markdown("##### Projeto")
        escolha("objetivo", "Objetivo")
        nomes = campos_de_polos(st.session_state.objetivo)
        if not nomes:
            st.caption("A análise não pede polos: ela só devolve o polinômio característico e as matrizes "
                       "**U** e **V**.")
        for nome in nomes:
            texto(nome, ROTULOS_DOS_CAMPOS_DE_POLOS[nome])
            previa_dos_polos(nome)

    st.caption(
        "Nas matrizes, `;` separa as linhas e o espaço separa os elementos: `-4 3 0; -1 -4 -1; 0 0 -2`. Em G(s), vale "
        "a expressão, como `s(s+3)`, ou os coeficientes em ordem decrescente de s. Nos polos, use vírgula entre eles "
        "e `±` para o par conjugado: `-1±0,1i, -5, -12`. No domínio discreto, as matrizes informadas são **G** e "
        "**H**, e os polos desejados são valores de z, como `-0.5±0.5i, 0.5`."
    )
    st.button("Resolver", type="primary", on_click=resolver, icon=":material/calculate:")


# Resultado -------------------------------------------------------------------

def roteiro():
    with st.container(border=True):
        st.markdown("##### O que você vai ver")
        for indice, passo in enumerate(PASSOS, start=1):
            st.markdown(f"{indice}. {passo['rotulo']}")


def resultado():
    pedido = st.session_state.resultado
    if pedido is None:
        roteiro()
        return
    try:
        with st.spinner("Calculando"):
            leitura = projeto_em_cache(json.dumps(pedido["valores"], sort_keys=True))
    except (ValueError, ZeroDivisionError, ArithmeticError, IndexError) as falha:
        st.error(f"Não foi possível concluir o projeto: {falha}")
        return
    if "erro" in leitura:
        st.error(leitura["erro"])
        return

    projeto = leitura["projeto"]
    questao = pedido["questao"]
    titulo = titulo_do_arquivo(projeto, questao)
    barra = st.columns([2, 2, 4], vertical_alignment="center")
    expandir = barra[0].toggle("Expandir todos os passos", key="expandir")
    barra[1].download_button(
        "Baixar PDF", data=lambda: gerar_html(titulo, [montar_documento(projeto, questao, aberto=True)]),
        file_name=f"{titulo}.html", mime="text/html", icon=":material/picture_as_pdf:", on_click="ignore",
        help="Baixa o relatório com todos os passos; abra o arquivo e use Imprimir → Salvar como PDF.",
    )
    barra[2].caption("Link que reabre o projeto: copie o endereço da barra do navegador.")
    renderizar(montar_documento(projeto, questao), expandir_tudo=expandir)


# Página ----------------------------------------------------------------------

iniciar_estado()
cabecalho()
questoes_da_lista()
formulario()
st.divider()
resultado()

st.markdown(f'<p class="rodape">{DISCIPLINA}<br>{AUTOR}</p>', unsafe_allow_html=True)
