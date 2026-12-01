"""Monta o Documento com o enunciado, os passos e o plano final de um projeto."""

from ..espaco.projeto import OBJETIVOS, projetar
from ..espaco.sistema import FORMAS
from ..formatacao.latex import razao_latex
from ..formatacao.matriz import lista_de_polos_latex, sistema_latex
from .documento import Documento
from .formulario import interpretar_formulario
from .passos import passos_de, plano_final

ROTULOS_DOS_POLOS = {
    "polosK": "\\text{Polos de malha fechada}",
    "polosL": "\\text{Polos do observador}",
    "polosSeguidor": "\\text{Polos do seguidor}",
}


def titulo_do_arquivo(projeto, questao=None):
    if questao:
        return f"{questao['exercicio']} - {questao['nome']}"
    return f"Projeto - {OBJETIVOS[projeto['objetivo']]['curto']}"


def _cabecalho(doc, projeto, questao):
    entrada, sistema = projeto["entrada"], projeto["sistema"]
    bloco = doc.enunciado(f"{questao['exercicio']} · {questao['nome']}" if questao else "Dados do projeto")
    for texto in (questao or {}).get("enunciado", []):
        bloco.paragrafo(texto)
    if sistema["origem"] == "transferencia":
        bloco.formula(f"G(s) = {razao_latex(sistema['entrada']['numerador'], sistema['entrada']['denominador'])} "
                      f"\\quad \\text{{({FORMAS[sistema['forma']]['nome']})}}")
    bloco.formula(sistema_latex(sistema))
    bloco.formula(f"\\text{{Objetivo: {OBJETIVOS[projeto['objetivo']]['nome']}}}")
    variavel = projeto["dominio"]["variavel"]
    for nome in OBJETIVOS[projeto["objetivo"]]["polos"]:
        bloco.formula(f"{ROTULOS_DOS_POLOS[nome]}: {lista_de_polos_latex(entrada[nome], variavel)}")


def montar_documento(projeto, questao=None, aberto=False):
    doc = Documento()
    _cabecalho(doc, projeto, questao)
    for passo in passos_de(projeto):
        passo["renderizar"](doc.secao(passo["titulo"], True), projeto)
    plano_final(doc, projeto, aberto)
    return doc


def documento_da_questao(exercicio, questao):
    """Resolve uma questão da lista inteira; usado no relatório da lista."""
    descricao = {**questao, "exercicio": exercicio["nome"]}
    leitura = interpretar_formulario(questao)
    try:
        if "erro" in leitura:
            raise ValueError(leitura["erro"])
        return montar_documento(projetar(leitura["entrada"]), descricao, aberto=True)
    except (ValueError, ZeroDivisionError, ArithmeticError, IndexError) as falha:
        doc = Documento()
        doc.enunciado(f"{exercicio['nome']} · {questao['nome']}")
        doc.aviso("erro", f"Não foi possível concluir o projeto: {falha}")
        return doc
