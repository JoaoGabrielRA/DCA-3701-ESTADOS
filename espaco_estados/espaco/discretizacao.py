"""Segurador de ordem zero pela exponencial da matriz aumentada: exp([A B; 0 0] T) = [G H; 0 1]."""

import numpy as np

from ..nucleo import matriz as M


def aumentar(a, b, periodo):
    ordem = a.shape[0]
    aumentada = np.zeros((ordem + 1, ordem + 1))
    aumentada[:ordem, :ordem] = a * periodo
    aumentada[:ordem, ordem] = b[:, 0] * periodo
    return aumentada


def discretizar(a, b, periodo):
    a, b = M.matriz(a), M.matriz(b)
    ordem = a.shape[0]
    aumentada = aumentar(a, b, periodo)
    exponencial = M.exponencial(aumentada)
    return {
        "periodo": periodo,
        "aumentada": aumentada,
        "exponencial": exponencial,
        "g": exponencial[:ordem, :ordem].copy(),
        "h": exponencial[:ordem, ordem:].copy(),
    }
