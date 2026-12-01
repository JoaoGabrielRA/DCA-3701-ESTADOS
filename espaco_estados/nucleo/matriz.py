"""Matrizes como arrays do NumPy: exponencial, escalonamento, inversa e Faddeev-LeVerrier."""

import math

import numpy as np

ORDEM_DE_TAYLOR = 18
NORMA_ALVO = 0.5
EPS = 1e-10


def matriz(a):
    return np.array(a, dtype=float)


def coluna(vetor):
    return np.array(vetor, dtype=float).reshape(-1, 1)


def linha(vetor):
    return np.array(vetor, dtype=float).reshape(1, -1)


def exponencial(a):
    """Taylor com escalonamento e quadraturas."""
    a = matriz(a)
    ordem = a.shape[0]
    norma = float(np.max(np.sum(np.abs(a), axis=1))) if ordem else 0.0
    quadraturas = math.ceil(math.log2(norma / NORMA_ALVO)) if norma > NORMA_ALVO else 0
    reduzida = a * 2.0 ** -quadraturas

    soma = np.eye(ordem)
    termo = np.eye(ordem)
    for k in range(1, ORDEM_DE_TAYLOR + 1):
        termo = (termo @ reduzida) / k
        soma = soma + termo

    for _ in range(quadraturas):
        soma = soma @ soma
    return soma


def potencias(a, expoente):
    saida = [np.eye(a.shape[0])]
    for _ in range(expoente):
        saida.append(saida[-1] @ a)
    return saida


def polinomio_de_matriz(a, p):
    ordem = a.shape[0]
    saida = np.zeros((ordem, ordem))
    termo = np.eye(ordem)
    for coeficiente in reversed(p):
        saida = saida + termo * coeficiente
        termo = termo @ a
    return saida


def _tolerancia(a):
    maior = float(np.max(np.abs(a))) if a.size else 0.0
    return max(EPS, 1e-12 * max(1.0, maior) * a.shape[0])


def escalonar(a):
    """Eliminação com pivô parcial: devolve posto e determinante (``None`` se não for quadrada)."""
    corpo = matriz(a).copy()
    linhas, colunas = corpo.shape
    tolerancia = _tolerancia(corpo)
    posto = 0
    determinante = 1.0 if linhas == colunas else None
    coluna_atual = 0

    while posto < linhas and coluna_atual < colunas:
        melhor = posto + int(np.argmax(np.abs(corpo[posto:, coluna_atual])))
        if abs(corpo[melhor, coluna_atual]) <= tolerancia:
            if determinante is not None:
                determinante = 0.0
            coluna_atual += 1
            continue
        if melhor != posto:
            corpo[[posto, melhor]] = corpo[[melhor, posto]]
            if determinante is not None:
                determinante = -determinante
        if determinante is not None:
            determinante *= corpo[posto, coluna_atual]
        for i in range(posto + 1, linhas):
            fator = corpo[i, coluna_atual] / corpo[posto, coluna_atual]
            if fator != 0:
                corpo[i, coluna_atual:] -= fator * corpo[posto, coluna_atual:]
        posto += 1
        coluna_atual += 1

    return {"posto": posto, "determinante": determinante, "triangular": corpo}


def posto(a):
    return escalonar(a)["posto"]


def determinante(a):
    return escalonar(a)["determinante"]


def inversa(a):
    """Gauss-Jordan; ``None`` quando a matriz é singular dentro da tolerância."""
    corpo = matriz(a).copy()
    ordem = corpo.shape[0]
    saida = np.eye(ordem)
    tolerancia = _tolerancia(corpo)

    for k in range(ordem):
        melhor = k + int(np.argmax(np.abs(corpo[k:, k])))
        if abs(corpo[melhor, k]) <= tolerancia:
            return None
        if melhor != k:
            corpo[[k, melhor]] = corpo[[melhor, k]]
            saida[[k, melhor]] = saida[[melhor, k]]
        pivo = corpo[k, k]
        corpo[k] /= pivo
        saida[k] /= pivo
        for i in range(ordem):
            if i == k:
                continue
            fator = corpo[i, k]
            if fator != 0:
                corpo[i] -= fator * corpo[k]
                saida[i] -= fator * saida[k]
    return saida


def caracteristico(a):
    """Faddeev-LeVerrier: M_1 = I, a_k = -tr(A M_k)/k, M_{k+1} = A M_k + a_k I."""
    a = matriz(a)
    ordem = a.shape[0]
    coeficientes = [1.0]
    passos = []
    acumulada = np.zeros((ordem, ordem))

    for k in range(1, ordem + 1):
        anterior = acumulada + np.eye(ordem) * coeficientes[k - 1]
        acumulada = a @ anterior
        traco = float(np.trace(acumulada))
        coeficiente = -traco / k
        coeficientes.append(coeficiente)
        passos.append({"ordem": k, "adjunta": anterior, "matriz": acumulada, "traco": traco,
                       "coeficiente": coeficiente})

    return {"coeficientes": coeficientes, "passos": passos}
