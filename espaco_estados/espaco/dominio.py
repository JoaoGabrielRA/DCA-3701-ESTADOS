"""Tempo contínuo, discreto e contínuo discretizado: símbolos e critério de estabilidade."""

TOLERANCIA = 1e-8

_CONTINUO = {
    "nome": "Tempo contínuo",
    "curto": "Tempo contínuo",
    "discreto": False,
    "discretiza": False,
    "variavel": "s",
    "indice": "t",
    "simboloA": "\\mathbf{A}",
    "simboloB": "\\mathbf{B}",
    "estado": "\\dot{\\mathbf{x}}(t)",
    "equacao": "\\dot{\\mathbf{x}}(t) = \\mathbf{A}\\mathbf{x}(t) + \\mathbf{B}u(t)",
    "saida": "y(t) = \\mathbf{C}\\mathbf{x}(t)",
    "realimentacao": "u(t) = \\mathbf{K}\\mathbf{x}(t)",
    "regiaoEstavel": "\\text{semiplano esquerdo}",
    "regiaoInstavel": "\\text{semiplano direito}",
    "regiaoMarginal": "\\text{sobre o eixo } j\\omega",
}

_DISCRETO = {
    "nome": "Tempo discreto",
    "curto": "Tempo discreto",
    "discreto": True,
    "discretiza": False,
    "variavel": "z",
    "indice": "k",
    "simboloA": "\\mathbf{G}",
    "simboloB": "\\mathbf{H}",
    "estado": "\\mathbf{x}(k+1)",
    "equacao": "\\mathbf{x}(k+1) = \\mathbf{G}\\mathbf{x}(k) + \\mathbf{H}u(k)",
    "saida": "y(k) = \\mathbf{C}\\mathbf{x}(k)",
    "realimentacao": "u(k) = \\mathbf{K}\\mathbf{x}(k)",
    "regiaoEstavel": "\\text{dentro do círculo}",
    "regiaoInstavel": "\\text{fora do círculo}",
    "regiaoMarginal": "\\text{sobre o círculo}",
}

DOMINIOS = {
    "continuo": _CONTINUO,
    "discreto": _DISCRETO,
    "discretizar": {**_DISCRETO, "nome": "Contínuo, discretizado com período T", "curto": "Discretizado",
                    "discretiza": True},
}


def dominio_de(nome):
    return DOMINIOS.get(nome, _CONTINUO)


def modulo(polo):
    return abs(complex(polo))


def classificar_polo(polo, discreto=False):
    if discreto:
        raio = modulo(polo)
        if raio < 1 - TOLERANCIA:
            return "estavel"
        if raio > 1 + TOLERANCIA:
            return "instavel"
        return "marginal"
    if polo.real < -TOLERANCIA:
        return "estavel"
    if polo.real > TOLERANCIA:
        return "instavel"
    return "marginal"


def todos_estaveis(polos, discreto=False):
    return all(classificar_polo(polo, discreto) == "estavel" for polo in polos)
