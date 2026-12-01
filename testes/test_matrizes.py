"""Inversa, posto, determinante, Faddeev-LeVerrier e a leitura de matrizes e de polos."""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from espaco_estados.nucleo import matriz as M
from espaco_estados.nucleo.entrada import interpretar_matriz
from espaco_estados.nucleo.polos import (
    conjugados_completos,
    interpretar_complexo,
    interpretar_polos,
    polinomio_dos_polos,
)
from espaco_estados.nucleo.raizes import raizes


def perto(recebido, esperado, tolerancia=1e-9):
    assert abs(recebido - esperado) < tolerancia, f"esperado {esperado}, recebido {recebido}"


def test_exponencial_de_matriz_diagonal():
    resultado = M.exponencial([[-2, 0], [0, 3]])
    perto(resultado[0, 0], math.exp(-2), 1e-12)
    perto(resultado[1, 1], math.exp(3), 1e-10)
    perto(resultado[0, 1], 0, 1e-14)


def test_inversa_desfaz_a_multiplicacao():
    a = M.matriz([[4, 7, 2], [3, 6, 1], [2, 5, 3]])
    assert np.allclose(a @ M.inversa(a), np.eye(3), atol=1e-10)


def test_inversa_de_matriz_singular_e_none():
    assert M.inversa([[1, 2], [2, 4]]) is None


def test_posto_e_determinante_de_matriz_singular():
    escalonada = M.escalonar([[1, 2, 3], [2, 4, 6], [1, 1, 1]])
    assert escalonada["posto"] == 2
    perto(escalonada["determinante"], 0, 1e-12)


def test_determinante_bate_com_a_expansao_manual():
    perto(M.determinante([[-4, 3, 0], [-1, -4, -1], [0, 0, -2]]), -38, 1e-10)


def test_polinomio_caracteristico_por_faddeev_leverrier():
    coeficientes = M.caracteristico([[-4, 3, 0], [-1, -4, -1], [0, 0, -2]])["coeficientes"]
    assert np.allclose(coeficientes, [1, 10, 35, 38], atol=1e-10)


def test_caracteristico_da_companheira_recupera_o_denominador():
    coeficientes = M.caracteristico([[0, 1, 0], [0, 0, 1], [-5, -7, -3]])["coeficientes"]
    assert np.allclose(coeficientes, [1, 3, 7, 5], atol=1e-10)


def test_cayley_hamilton():
    a = M.matriz([[-5, 1, 0], [2, 7, -1], [0, -3, 6]])
    coeficientes = M.caracteristico(a)["coeficientes"]
    assert np.allclose(M.polinomio_de_matriz(a, coeficientes), np.zeros((3, 3)), atol=1e-8)


def test_leitura_de_matriz_por_linhas():
    assert interpretar_matriz("-4 3 0; -1 -4 -1; 0 0 -2") == [[-4, 3, 0], [-1, -4, -1], [0, 0, -2]]
    assert interpretar_matriz("1 2; 3") is None
    assert interpretar_matriz("a b") is None


def test_polo_complexo_em_varias_grafias():
    perto(interpretar_complexo("-2+1i").imag, 1)
    perto(interpretar_complexo("-2+i").imag, 1)
    perto(interpretar_complexo("-2-j").imag, -1)
    perto(interpretar_complexo("3").real, 3)
    perto(interpretar_complexo("0,5i").imag, 0.5)
    assert interpretar_complexo("xyz") is None


def test_lista_de_polos_expande_o_mais_ou_menos():
    polos = interpretar_polos("-1±0,1i, -5, -12")
    assert len(polos) == 4
    perto(polos[0].imag, 0.1)
    perto(polos[1].imag, -0.1)
    perto(polos[3].real, -12)


def test_lista_separada_por_espaco():
    polos = interpretar_polos("-4 -4 -5")
    assert len(polos) == 3
    perto(polos[2].real, -5)


def test_polo_complexo_sem_conjugado_e_recusado():
    assert not conjugados_completos(interpretar_polos("-1+1i, -5"))
    assert conjugados_completos(interpretar_polos("-1±1i"))


def test_polinomio_dos_polos_tem_coeficientes_reais():
    assert np.allclose(polinomio_dos_polos(interpretar_polos("-2±1i, -10")), [1, 14, 45, 50], atol=1e-9)


def test_raizes_do_polinomio_desejado_voltam_aos_polos():
    polos = interpretar_polos("-1±0,1i, -5, -12")
    encontradas = raizes(polinomio_dos_polos(polos))
    for alvo in polos:
        perto(min(abs(z - alvo) for z in encontradas), 0, 1e-7)
