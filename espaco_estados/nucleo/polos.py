"""Listas de polos digitadas como ``-1±0,1i, -5, -12``."""

import math
import re

TOLERANCIA = 1e-7
NUMERO = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")


def _termos(texto):
    return re.findall(r"[+-]?[^+-]+", texto)


def interpretar_complexo(bruto):
    texto = re.sub(r"\s+", "", str(bruto))
    texto = re.sub(r"[jJ]", "i", texto)
    texto = re.sub(r",(?=\d)", ".", texto)
    if texto == "":
        return None
    re_total = 0.0
    im_total = 0.0
    for termo in _termos(texto):
        imaginario = termo.endswith("i")
        corpo = termo[:-1] if imaginario else termo
        if corpo in ("", "+"):
            valor = 1.0 if imaginario else None
        elif corpo == "-":
            valor = -1.0 if imaginario else None
        else:
            valor = float(corpo) if NUMERO.match(corpo) else None
        if valor is None or not math.isfinite(valor):
            return None
        if imaginario:
            im_total += valor
        else:
            re_total += valor
    return complex(re_total, im_total)


def interpretar_polos(texto):
    if not isinstance(texto, str) or texto.strip() == "":
        return None
    normalizado = re.sub(r",(?=\d)", ".", texto)
    separador = r"[,;]+" if re.search(r"[,;]", normalizado) else r"\s+"
    itens = [item for item in re.split(separador, normalizado.strip()) if item.strip()]
    saida = []
    for item in itens:
        if "±" in item:
            positivo = interpretar_complexo(item.replace("±", "+"))
            negativo = interpretar_complexo(item.replace("±", "-"))
            if positivo is None or negativo is None:
                return None
            saida.extend([positivo, negativo])
            continue
        polo = interpretar_complexo(item)
        if polo is None:
            return None
        saida.append(polo)
    return saida or None


def conjugados_completos(polos):
    usados = [False] * len(polos)
    for i, atual in enumerate(polos):
        if usados[i] or abs(atual.imag) < TOLERANCIA:
            continue
        parceiro = next(
            (j for j, outro in enumerate(polos)
             if j != i and not usados[j] and abs(outro - atual.conjugate()) < TOLERANCIA),
            -1,
        )
        if parceiro < 0:
            return False
        usados[i] = True
        usados[parceiro] = True
    return True


def polinomio_dos_polos(polos):
    coeficientes = [1 + 0j]
    for polo in polos:
        proximo = [0j] * (len(coeficientes) + 1)
        for i, valor in enumerate(coeficientes):
            proximo[i] += valor
            proximo[i + 1] -= valor * polo
        coeficientes = proximo
    return [valor.real for valor in coeficientes]
