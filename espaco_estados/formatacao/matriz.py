"""Matrizes, sistemas, listas de polos e tabelas em LaTeX."""

from .latex import complexo_latex
from .numero import numero_latex

EPS = 1e-10


def _arredondar(valor, decimais):
    if decimais is None:
        return float(valor)
    limpo = float(f"{float(valor):.{decimais}f}")
    return 0.0 if abs(limpo) < EPS else limpo


def matriz_latex(matriz, decimais=4, delimitador="b"):
    corpo = " \\\\ ".join(
        " & ".join(numero_latex(_arredondar(valor, decimais)) for valor in linha) for linha in matriz
    )
    return f"\\begin{{{delimitador}matrix}} {corpo} \\end{{{delimitador}matrix}}"


def sistema_latex(sistema):
    discreto = sistema.get("discreto") is True
    nome_a = "\\mathbf{G}" if discreto else "\\mathbf{A}"
    nome_b = "\\mathbf{H}" if discreto else "\\mathbf{B}"
    partes = [
        f"{nome_a} = {matriz_latex(sistema['a'])}",
        f"{nome_b} = {matriz_latex(sistema['b'])}",
        f"\\mathbf{{C}} = {matriz_latex(sistema['c'])}",
    ]
    if abs(sistema.get("direto") or 0) > EPS:
        partes.append(f"D = {numero_latex(sistema['direto'])}")
    return ", \\qquad ".join(partes)


def lista_de_polos_latex(polos, simbolo="s", decimais=4):
    return ", \\qquad ".join(
        f"{simbolo}_{{{indice}}} = {complexo_latex(polo, decimais)}" for indice, polo in enumerate(polos, start=1)
    )


def tabela_latex(cabecalho, linhas):
    formato = "l|" + "|".join("c" * (len(cabecalho) - 1))
    corpo = " \\\\ ".join(" & ".join(linha) for linha in linhas)
    return f"\\begin{{array}}{{{formato}}} {' & '.join(cabecalho)} \\\\ \\hline {corpo} \\end{{array}}"
