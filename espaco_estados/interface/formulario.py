"""Campos do formulário, valores padrão e a leitura que vira a entrada de ``projetar``."""

import math

from ..espaco.dominio import DOMINIOS, dominio_de
from ..espaco.projeto import OBJETIVOS
from ..nucleo.entrada import interpretar_matriz, interpretar_numero, interpretar_polinomio
from ..nucleo.polos import conjugados_completos, interpretar_polos

CAMPOS = [
    "dominio", "periodo", "fonte", "matrizA", "matrizB", "matrizC", "numerador", "denominador", "forma",
    "objetivo", "polosK", "polosL", "polosSeguidor",
]

CAMPOS_FIXOS = ["dominio", "fonte", "objetivo"]

CAMPOS_POR_FONTE = {
    "matrizes": ["matrizA", "matrizB", "matrizC"],
    "transferencia": ["numerador", "denominador", "forma"],
}

VALORES_PADRAO = {
    "dominio": "continuo",
    "periodo": "1",
    "fonte": "matrizes",
    "matrizA": "-4 3 0; -1 -4 -1; 0 0 -2",
    "matrizB": "0; 0; 3",
    "matrizC": "1 0 0",
    "numerador": "3 4 -2",
    "denominador": "1 3 7 5",
    "forma": "controlavel",
    "objetivo": "analise",
    "polosK": "-2±1i, -10",
    "polosL": "-1±1i, -10",
    "polosSeguidor": "-1±0,1i, -5, -12",
}

DOMINIOS_DO_FORMULARIO = {
    "continuo": "Tempo contínuo",
    "discreto": "Tempo discreto",
    "discretizar": "Contínuo, discretizar com T",
}
FONTES = {"matrizes": "Matrizes A, B e C", "transferencia": "Função de transferência G(s)"}
FORMAS_DO_FORMULARIO = {"controlavel": "Forma canônica controlável", "observavel": "Forma canônica observável"}
OBJETIVOS_DO_FORMULARIO = {nome: objetivo["nome"] for nome, objetivo in OBJETIVOS.items()}

ROTULOS_DOS_POLOS = {
    "polosK": "polos de malha fechada",
    "polosL": "polos do observador",
    "polosSeguidor": "polos do seguidor",
}


def campos_de_polos(objetivo):
    return OBJETIVOS.get(objetivo, OBJETIVOS["analise"])["polos"]


def campos_do_endereco(valores):
    """Só os campos que importam para o projeto aberto vão para a barra de endereços."""
    nomes = list(CAMPOS_FIXOS)
    if dominio_de(valores["dominio"])["discretiza"]:
        nomes.append("periodo")
    nomes += CAMPOS_POR_FONTE.get(valores["fonte"], [])
    nomes += campos_de_polos(valores["objetivo"])
    return {nome: str(valores[nome]).strip() for nome in nomes}


def _interpretar_planta(valores):
    if valores["fonte"] == "transferencia":
        numerador = interpretar_polinomio(str(valores.get("numerador") or ""))
        denominador = interpretar_polinomio(str(valores.get("denominador") or ""))
        if numerador is None or denominador is None:
            return {"erro": "Confira $G(s)$: use coeficientes em ordem decrescente de $s$, como “1 3 7 5”, "
                            "ou a expressão, como “s(s+3)”."}
        if all(valor == 0 for valor in denominador):
            return {"erro": "O denominador de $G(s)$ não pode ser nulo."}
        return {"planta": {
            "fonte": "transferencia",
            "numerador": numerador,
            "denominador": denominador,
            "forma": "observavel" if valores.get("forma") == "observavel" else "controlavel",
        }}

    a = interpretar_matriz(str(valores.get("matrizA") or ""))
    b = interpretar_matriz(str(valores.get("matrizB") or ""))
    c = interpretar_matriz(str(valores.get("matrizC") or ""))
    if a is None or b is None or c is None:
        return {"erro": "Confira as matrizes: separe as linhas por “;” e os elementos por espaço, "
                        "como “-4 3 0; -1 -4 -1; 0 0 -2”."}
    if len(a) != len(a[0]):
        return {"erro": "A matriz $\\mathbf{A}$ precisa ser quadrada."}
    ordem = len(a)
    # B digitada como linha e C como coluna também valem.
    coluna = [[valor] for valor in b[0]] if len(b) == 1 and len(b[0]) == ordem else b
    if len(coluna) != ordem or any(len(item) != 1 for item in coluna):
        return {"erro": f"A matriz $\\mathbf{{B}}$ precisa ter {ordem} linhas e uma coluna."}
    linha = [[item[0] for item in c]] if len(c) == ordem and len(c[0]) == 1 else c
    if len(linha) != 1 or len(linha[0]) != ordem:
        return {"erro": f"A matriz $\\mathbf{{C}}$ precisa ter uma linha e {ordem} colunas."}
    return {"planta": {"fonte": "matrizes", "a": a, "b": coluna, "c": linha}}


def _ordem_da_planta(planta):
    if planta["fonte"] == "matrizes":
        return len(planta["a"])
    denominador = planta["denominador"]
    inicio = 0
    while inicio < len(denominador) - 1 and denominador[inicio] == 0:
        inicio += 1
    return len(denominador) - inicio - 1


def _interpretar_polos_de(valores, nome, ordem_esperada):
    rotulo = ROTULOS_DOS_POLOS[nome]
    polos = interpretar_polos(str(valores.get(nome) or ""))
    if polos is None:
        return {"erro": f"Confira os {rotulo}: separe por vírgula, como “-2±1i, -10” ou “-4, -4, -5”."}
    if not conjugados_completos(polos):
        return {"erro": f"Cada polo complexo dos {rotulo} precisa aparecer com o conjugado; "
                        "use “±” para informar o par de uma vez."}
    if len(polos) != ordem_esperada:
        return {"erro": f"São esperados {ordem_esperada} {rotulo}, mas foram informados {len(polos)}."}
    return {"polos": polos}


def interpretar_formulario(dados):
    valores = {**VALORES_PADRAO, **dados}
    leitura = _interpretar_planta(valores)
    if "erro" in leitura:
        return leitura

    objetivo = valores["objetivo"] if valores["objetivo"] in OBJETIVOS else "analise"
    ordem = _ordem_da_planta(leitura["planta"])
    if ordem < 1:
        return {"erro": "O sistema precisa ter ordem pelo menos 1."}

    nome_do_dominio = valores["dominio"] if valores["dominio"] in DOMINIOS else "continuo"
    entrada = {**leitura["planta"], "objetivo": objetivo, "dominio": nome_do_dominio}

    if dominio_de(nome_do_dominio)["discretiza"]:
        periodo = interpretar_numero(str(valores.get("periodo") or ""), math.nan)
        if not math.isfinite(periodo) or periodo <= 0:
            return {"erro": "Confira o período de amostragem $T$: use um número maior que zero, como “1”."}
        entrada["periodo"] = periodo

    for nome in campos_de_polos(objetivo):
        esperada = ordem + 1 if nome == "polosSeguidor" else ordem
        polos = _interpretar_polos_de(valores, nome, esperada)
        if "erro" in polos:
            return polos
        entrada[nome] = polos["polos"]
    return {"entrada": entrada}
