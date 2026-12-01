"""Fórmula de Ackermann para a realimentação de estados (K) e para o observador (L)."""

import numpy as np

from ..nucleo import matriz as M
from ..nucleo.polos import polinomio_dos_polos
from ..nucleo.raizes import ordenar_para_exibicao, raizes
from .analise import controlabilidade, observabilidade


def _ultima_linha(ordem):
    return M.linha([1.0 if j == ordem - 1 else 0.0 for j in range(ordem)])


def _ultima_coluna(ordem):
    return M.coluna([1.0 if i == ordem - 1 else 0.0 for i in range(ordem)])


def avaliar_na_matriz(a, coeficientes):
    """q(A) termo a termo (Cayley-Hamilton)."""
    grau = len(coeficientes) - 1
    potencias = M.potencias(a, grau)
    termos = [
        {"coeficiente": c, "expoente": grau - k, "potencia": potencias[grau - k], "parcela": potencias[grau - k] * c}
        for k, c in enumerate(coeficientes)
    ]
    total = sum((termo["parcela"] for termo in termos), np.zeros_like(a))
    return {"termos": termos, "total": total, "potencias": potencias}


def projetar_realimentacao(sistema, polos_desejados):
    """K = -[0 ... 1] U^{-1} q_c(A), na convenção u = Kx."""
    a, b = sistema["a"], sistema["b"]
    ordem = a.shape[0]
    controle = controlabilidade(a, b)

    if not controle["completa"]:
        return {
            "viavel": False,
            "controle": controle,
            "motivo": "O sistema não é controlável, então os polos de malha fechada não podem ser alocados livremente.",
        }

    desejado = polinomio_dos_polos(polos_desejados)
    avaliacao = avaliar_na_matriz(a, desejado)
    seletor = _ultima_linha(ordem)
    intermediaria = seletor @ controle["inversa"]
    ganho = -(intermediaria @ avaliacao["total"])
    malha_fechada = a + b @ ganho
    obtido = M.caracteristico(malha_fechada)["coeficientes"]

    return {
        "viavel": True,
        "controle": controle,
        "desejado": desejado,
        "avaliacao": avaliacao,
        "seletor": seletor,
        "intermediaria": intermediaria,
        "ganho": ganho,
        "ganhoNegativo": -ganho,
        "malhaFechada": malha_fechada,
        "caracteristicoObtido": obtido,
        "polosObtidos": ordenar_para_exibicao(raizes(obtido)),
        "polosDesejados": list(polos_desejados),
    }


def projetar_observador(sistema, polos_desejados):
    """L = q_o(A) V^{-1} [0 ... 1]^T."""
    a, c = sistema["a"], sistema["c"]
    ordem = a.shape[0]
    observacao = observabilidade(a, c)

    if not observacao["completa"]:
        return {
            "viavel": False,
            "observacao": observacao,
            "motivo": "O sistema não é observável, então os polos do observador não podem ser alocados livremente.",
        }

    desejado = polinomio_dos_polos(polos_desejados)
    avaliacao = avaliar_na_matriz(a, desejado)
    seletor = _ultima_coluna(ordem)
    intermediaria = observacao["inversa"] @ seletor
    ganho = avaliacao["total"] @ intermediaria
    erro = a - ganho @ c
    obtido = M.caracteristico(erro)["coeficientes"]

    return {
        "viavel": True,
        "observacao": observacao,
        "desejado": desejado,
        "avaliacao": avaliacao,
        "seletor": seletor,
        "intermediaria": intermediaria,
        "ganho": ganho,
        "erro": erro,
        "caracteristicoObtido": obtido,
        "polosObtidos": ordenar_para_exibicao(raizes(obtido)),
        "polosDesejados": list(polos_desejados),
    }
