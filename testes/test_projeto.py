"""Mesmos casos da suíte original: as questões dos quatro exercícios, os casos recusados e a simulação."""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from espaco_estados.espaco.alocacao import projetar_observador, projetar_realimentacao
from espaco_estados.espaco.analise import controlabilidade, estabilidade, observabilidade
from espaco_estados.espaco.discretizacao import discretizar
from espaco_estados.espaco.dominio import classificar_polo, modulo
from espaco_estados.espaco.projeto import projetar
from espaco_estados.espaco.seguidor import projetar_seguidor
from espaco_estados.espaco.simulacao import medir, simular, simular_discreto
from espaco_estados.espaco.sistema import (
    forma_controlavel,
    forma_observavel,
    funcao_de_transferencia,
    separar_parte_direta,
)
from espaco_estados.nucleo import matriz as M
from espaco_estados.nucleo.polos import interpretar_polos as ip


def perto(recebido, esperado, tolerancia=1e-6):
    assert abs(recebido - esperado) < tolerancia, f"esperado {esperado}, recebido {recebido}"


def conferir_alocacao(obtidos, texto, tolerancia=1e-6):
    desejados = ip(texto)
    assert len(obtidos) == len(desejados), "quantidade de polos"
    for alvo in desejados:
        perto(min(abs(polo - alvo) for polo in obtidos), 0, tolerancia)


def matrizes(a, b, c):
    return {"fonte": "matrizes", "a": a, "b": b, "c": c}


SISTEMA_1 = matrizes([[-4, 3, 0], [-1, -4, -1], [0, 0, -2]], [[0], [0], [3]], [[1, 0, 0]])
SISTEMA_2 = matrizes([[-5, 1, 0], [2, 7, -1], [0, -3, 6]], [[0], [0], [1]], [[1, -2, 3]])
G_TERCEIRA = {"numerador": [3, 4, -2], "denominador": [1, 3, 7, 5]}


def test_questao_1_sistema_1_estavel_controlavel_observavel():
    analise = projetar({**SISTEMA_1, "objetivo": "analise"})["analise"]
    assert np.allclose(analise["estabilidade"]["coeficientes"], [1, 10, 35, 38], atol=1e-9)
    assert analise["estabilidade"]["estavel"]
    perto(analise["controlabilidade"]["determinante"], -81, 1e-9)
    assert analise["controlabilidade"]["completa"]
    perto(analise["observabilidade"]["determinante"], -9, 1e-9)
    assert analise["observabilidade"]["completa"]


def test_questao_1_sistema_2_instavel_controlavel_observavel():
    analise = projetar({**SISTEMA_2, "objetivo": "analise"})["analise"]
    assert np.allclose(analise["estabilidade"]["coeficientes"], [1, -8, -28, 207], atol=1e-9)
    assert not analise["estabilidade"]["estavel"]
    assert analise["controlabilidade"]["completa"]
    assert analise["observabilidade"]["completa"]


def test_questao_2_k_e_l_do_sistema_1():
    projeto = projetar({**SISTEMA_1, "objetivo": "completo", "polosK": ip("-2±1i, -10"), "polosL": ip("-1±1i, -10")})
    assert projeto["realimentacao"]["viavel"]
    conferir_alocacao(projeto["realimentacao"]["polosObtidos"], "-2±1i, -10")
    assert np.allclose(projeto["realimentacao"]["ganho"][0], [8 / 3, -22 / 3, -4 / 3], atol=1e-8)
    assert projeto["observador"]["viavel"]
    conferir_alocacao(projeto["observador"]["polosObtidos"], "-1±1i, -10")


def test_questao_3_k_e_l_do_sistema_2():
    projeto = projetar({**SISTEMA_2, "objetivo": "completo", "polosK": ip("-2±1i, -10"), "polosL": ip("-1±1i, -10")})
    conferir_alocacao(projeto["realimentacao"]["polosObtidos"], "-2±1i, -10", 1e-5)
    conferir_alocacao(projeto["observador"]["polosObtidos"], "-1±1i, -10", 1e-5)
    assert np.allclose(projeto["realimentacao"]["ganho"][0], [72, 117, -22], atol=1e-6)


def test_principio_da_separacao():
    projeto = projetar({**SISTEMA_1, "objetivo": "completo", "polosK": ip("-2±1i, -10"), "polosL": ip("-1±1i, -10")})
    polos = projeto["compensado"]["polos"]
    assert len(polos) == 6
    conferir_alocacao([p for p in polos if abs(p.real + 2) < 0.5 or p.real < -9], "-2±1i, -10, -10", 1e-5)


def test_forma_canonica_controlavel():
    sistema = forma_controlavel(G_TERCEIRA["numerador"], G_TERCEIRA["denominador"])
    assert np.array_equal(sistema["a"], [[0, 1, 0], [0, 0, 1], [-5, -7, -3]])
    assert np.array_equal(sistema["b"], [[0], [0], [1]])
    assert np.array_equal(sistema["c"], [[-2, 4, 3]])


def test_forma_canonica_observavel_da_mesma_g():
    sistema = forma_observavel(G_TERCEIRA["numerador"], G_TERCEIRA["denominador"])
    assert np.array_equal(sistema["c"], [[0, 0, 1]])
    tf = funcao_de_transferencia(sistema["a"], sistema["b"], sistema["c"], sistema["direto"])
    assert np.allclose(tf["numerador"], G_TERCEIRA["numerador"], atol=1e-9)
    assert np.allclose(tf["denominador"], G_TERCEIRA["denominador"], atol=1e-9)


def test_parte_direta():
    partes = separar_parte_direta([2, 1, 0], [1, 3, 2])
    perto(partes["direto"], 2)
    assert np.allclose(partes["numerador"], [-5, -4], atol=1e-12)


def test_questao_4_observador_e_realimentacao():
    base = {"fonte": "transferencia", **G_TERCEIRA, "forma": "controlavel"}
    com_observador = projetar({**base, "objetivo": "observador", "polosL": ip("-1,-1,-2")})
    conferir_alocacao(com_observador["observador"]["polosObtidos"], "-1,-1,-2", 1e-5)
    com_ganho = projetar({**base, "objetivo": "realimentacao", "polosK": ip("-4,-4,-5")})
    assert np.allclose(com_ganho["realimentacao"]["ganho"][0], [-75, -49, -10], atol=1e-8)
    conferir_alocacao(com_ganho["realimentacao"]["polosObtidos"], "-4,-4,-5", 1e-5)


def test_exercicio_2_questao_1_seguidor_da_canonica():
    projeto = projetar({"fonte": "transferencia", **G_TERCEIRA, "forma": "controlavel", "objetivo": "seguidor",
                        "polosSeguidor": ip("-1±0,1i, -5, -12")})
    seguidor = projeto["seguidor"]
    assert seguidor["viavel"]
    conferir_alocacao(seguidor["polosObtidos"], "-1±0,1i, -5, -12", 1e-5)
    perto(seguidor["ganhoEstatico"], 1, 1e-9)
    assert seguidor["ganhoEstados"].shape == (1, 3)


def test_exercicio_2_questao_2_seguidor_das_matrizes():
    projeto = projetar({**matrizes([[-6, 1, 0], [-11, 0, 1], [-6, 0, 0]], [[2], [6], [2]], [[1, 0, 0]]),
                        "objetivo": "seguidor", "polosSeguidor": ip("-1±0,1i, -5, -12")})
    conferir_alocacao(projeto["seguidor"]["polosObtidos"], "-1±0,1i, -5, -12", 1e-5)
    perto(projeto["seguidor"]["ganhoEstatico"], 1, 1e-9)


def test_exercicio_2_questao_3_planta_com_integrador():
    projeto = projetar({"fonte": "transferencia", "numerador": [2, 1], "denominador": [1, 3, 0],
                        "forma": "controlavel", "objetivo": "seguidor", "polosSeguidor": ip("-1,-1,-1")})
    seguidor = projeto["seguidor"]
    assert seguidor["viavel"]
    conferir_alocacao(seguidor["polosObtidos"], "-1,-1,-1", 1e-4)
    perto(seguidor["ganhoIntegral"], 1, 1e-8)
    perto(seguidor["ganhoEstatico"], 1, 1e-9)


def test_exercicio_2_questao_4_canonica_observavel():
    projeto = projetar({"fonte": "transferencia", "numerador": [3], "denominador": [1, 2, -4],
                        "forma": "observavel", "objetivo": "seguidor", "polosSeguidor": ip("-2,-2,-3")})
    assert np.array_equal(projeto["sistema"]["a"], [[0, 4], [1, -2]])
    assert np.array_equal(projeto["sistema"]["b"], [[3], [0]])
    conferir_alocacao(projeto["seguidor"]["polosObtidos"], "-2,-2,-3", 1e-5)
    perto(projeto["seguidor"]["ganhoIntegral"], 4, 1e-7)
    perto(projeto["seguidor"]["ganhoEstatico"], 1, 1e-9)


def _sistema(a, b, c):
    return {"a": M.matriz(a), "b": M.matriz(b), "c": M.matriz(c)}


def test_nao_controlavel_bloqueia_alocacao():
    resultado = projetar_realimentacao(_sistema([[1, 0], [0, 2]], [[1], [0]], [[1, 0]]), ip("-1,-2"))
    assert not resultado["viavel"]
    assert "não é controlável" in resultado["motivo"]


def test_nao_observavel_bloqueia_observador():
    resultado = projetar_observador(_sistema([[1, 0], [0, 2]], [[1], [1]], [[1, 0]]), ip("-1,-2"))
    assert not resultado["viavel"]
    assert "não é observável" in resultado["motivo"]


def test_seguidor_recusa_quantidade_errada_de_polos():
    resultado = projetar_seguidor(_sistema([[0, 1], [0, -3]], [[0], [1]], [[1, 2]]), ip("-1,-1"))
    assert not resultado["viavel"]
    assert "3 polos" in resultado["motivo"]


def test_seguidor_recusa_planta_com_zero_na_origem():
    sem_zero = projetar_seguidor(_sistema([[0, 1], [-2, -3]], [[0], [1]], [[1, 0]]), ip("-1,-2,-3"))
    assert sem_zero["viavel"], "sem zero na origem o projeto fecha"
    com_zero = projetar_seguidor(_sistema([[0, 1], [-2, -3]], [[0], [1]], [[0, 1]]), ip("-1,-2,-3"))
    assert not com_zero["viavel"]


def test_simulacao_do_degrau_chega_ao_ganho_estatico():
    a, b, c = M.matriz([[0, 1], [-2, -3]]), M.matriz([[0], [1]]), M.matriz([[2, 0]])
    simulacao = simular(a, b, c, duracao=20)
    esperado = float((c @ M.inversa(-a) @ b)[0, 0])
    perto(simulacao["saidas"][-1], esperado, 1e-6)
    assert medir(simulacao, esperado)["sobressinal"] >= 0


def test_resposta_do_seguidor_estaciona_na_referencia():
    projeto = projetar({"fonte": "transferencia", **G_TERCEIRA, "forma": "controlavel", "objetivo": "seguidor",
                        "polosSeguidor": ip("-1±0,1i, -5, -12")})
    perto(projeto["respostaDoSeguidor"]["simulacao"]["saidas"][-1], 1, 5e-3)


def test_polo_sobre_o_eixo_imaginario_e_marginal():
    analise = estabilidade(M.matriz([[0, 1], [-1, 0]]))
    assert not analise["estavel"]
    assert analise["marginal"]


def test_canonica_tem_u_e_v_de_posto_completo():
    sistema = forma_controlavel(G_TERCEIRA["numerador"], G_TERCEIRA["denominador"])
    assert controlabilidade(sistema["a"], sistema["b"])["completa"]
    assert observabilidade(sistema["a"], sistema["c"])["completa"]


DISCRETO_Q1 = _sistema([[1.0, 0.1], [0.5, 0.1]], [[1.0], [0.1]], [[1, 1]])


def test_exercicio_3_questao_1_polo_fora_do_circulo():
    analise = estabilidade(DISCRETO_Q1["a"], True)
    perto(analise["coeficientes"][1], -1.1)
    perto(analise["coeficientes"][2], 0.05)
    modulos = sorted((modulo(p) for p in analise["polos"]), reverse=True)
    perto(modulos[0], (1.1 + math.sqrt(1.01)) / 2, 1e-9)
    perto(modulos[1], (1.1 - math.sqrt(1.01)) / 2, 1e-9)
    assert not analise["estavel"]
    assert analise["discreto"]


def test_exercicio_3_questao_1_controlavel_e_observavel():
    controle = controlabilidade(DISCRETO_Q1["a"], DISCRETO_Q1["b"])
    observacao = observabilidade(DISCRETO_Q1["a"], DISCRETO_Q1["c"])
    perto(controle["determinante"], 0.409, 1e-9)
    assert controle["completa"]
    perto(observacao["determinante"], -1.3, 1e-9)
    assert observacao["completa"]


def test_criterio_de_estabilidade_muda_com_o_dominio():
    dentro, fora, sobre = 0.5 + 0.5j, -1.2 + 0j, 1j
    assert classificar_polo(dentro, True) == "estavel"
    assert classificar_polo(dentro, False) == "instavel"
    assert classificar_polo(fora, True) == "instavel"
    assert classificar_polo(fora, False) == "estavel"
    assert classificar_polo(sobre, True) == "marginal"


def test_exercicio_3_questao_3_duplo_integrador_discretizado():
    resultado = discretizar([[0, 1], [0, 0]], [[0], [1]], 1)
    assert np.allclose(resultado["g"], [[1, 1], [0, 1]], atol=1e-6)
    assert np.allclose(resultado["h"], [[0.5], [1]], atol=1e-6)


def test_discretizacao_bate_com_a_formula_fechada():
    resultado = discretizar([[-2]], [[1]], 0.25)
    perto(resultado["g"][0, 0], math.exp(-0.5), 1e-10)
    perto(resultado["h"][0, 0], (1 - math.exp(-0.5)) / 2, 1e-10)


def test_exercicio_3_questao_3_k_e_l_sobre_o_modelo_discretizado():
    projeto = projetar({**matrizes([[0, 1], [0, 0]], [[0], [1]], [[1, 1]]), "dominio": "discretizar", "periodo": 1,
                        "objetivo": "completo", "polosK": ip("0.25±0.5i"), "polosL": ip("-0.5, 0.5")})
    assert projeto["sistema"]["discreto"]
    perto(projeto["sistema"]["a"][0, 1], 1)
    perto(projeto["sistema"]["b"][0, 0], 0.5)
    assert projeto["realimentacao"]["viavel"]
    conferir_alocacao(projeto["realimentacao"]["polosObtidos"], "0.25±0.5i")
    assert projeto["observador"]["viavel"]
    conferir_alocacao(projeto["observador"]["polosObtidos"], "-0.5, 0.5")
    assert projeto["resposta"] is not None


def test_exercicio_3_questao_2_planta_discreta_de_terceira_ordem():
    projeto = projetar({
        **matrizes([[0.0877, 0.1786, -0.0691], [-0.0595, 0.0877, -0.1056], [0.0, 0.0, 0.3679]],
                   [[-0.0561], [-0.1438], [0.9482]], [[1, 0, 0]]),
        "dominio": "discreto", "objetivo": "completo",
        "polosK": ip("-0.5±0.5i, 0.5"), "polosL": ip("0.9±0.1i, 0.1"),
    })
    assert projeto["realimentacao"]["viavel"]
    conferir_alocacao(projeto["realimentacao"]["polosObtidos"], "-0.5±0.5i, 0.5", 1e-5)
    assert projeto["observador"]["viavel"]
    conferir_alocacao(projeto["observador"]["polosObtidos"], "0.9±0.1i, 0.1", 1e-5)


def test_recursao_discreta_estaciona_no_ganho_estatico():
    simulacao = simular_discreto(M.matriz([[0.5, 0], [0, 0.25]]), M.matriz([[1], [1]]), M.matriz([[1, 1]]),
                                 amostras=120)
    perto(simulacao["saidas"][-1], 1 / (1 - 0.5) + 1 / (1 - 0.25), 1e-9)


def test_simulacao_discreta_anda_em_passos_de_t():
    simulacao = simular_discreto(M.matriz([[0.5]]), M.matriz([[1]]), M.matriz([[1]]), amostras=4, periodo=0.2)
    perto(simulacao["tempos"][0], 0)
    perto(simulacao["tempos"][1], 0.2)
    perto(simulacao["tempos"][4], 0.8)
    assert simulacao["discreta"]


def test_seguidor_discreto_usa_acumulador():
    projeto = projetar({**matrizes([[0.5]], [[1]], [[1]]), "dominio": "discreto", "objetivo": "seguidor",
                        "polosSeguidor": ip("0.3, 0.4")})
    seguidor = projeto["seguidor"]
    assert seguidor["viavel"]
    conferir_alocacao(seguidor["polosObtidos"], "0.3, 0.4")
    perto(seguidor["aumentado"]["a"][1, 1], 1)
    perto(seguidor["ganhoEstatico"], 1, 1e-9)
    perto(projeto["respostaDoSeguidor"]["simulacao"]["saidas"][-1], 1, 1e-3)


def test_seguidor_continuo_mantem_o_canto_em_zero():
    projeto = projetar({**matrizes([[-2]], [[1]], [[1]]), "objetivo": "seguidor", "polosSeguidor": ip("-3, -4")})
    assert projeto["seguidor"]["viavel"]
    perto(projeto["seguidor"]["aumentado"]["a"][1, 1], 0)
    perto(projeto["seguidor"]["ganhoEstatico"], 1, 1e-9)


def test_exercicio_4_questao_1_canonica_controlavel():
    sistema = forma_controlavel([3, -2], [1, 1, 0])
    assert np.allclose(sistema["a"], [[0, 1], [0, -1]], atol=1e-9)
    assert np.allclose(sistema["b"], [[0], [1]], atol=1e-9)
    assert np.allclose(sistema["c"], [[-2, 3]], atol=1e-9)


def test_exercicio_4_questao_1_g_e_h_batem_com_a_formula_fechada():
    resultado = discretizar([[0, 1], [0, -1]], [[0], [1]], 1)
    e = math.exp(-1)
    assert np.allclose(resultado["g"], [[1, 1 - e], [0, e]], atol=1e-9)
    assert np.allclose(resultado["h"], [[e], [1 - e]], atol=1e-9)


def test_exercicio_4_questao_1_seguidor_sobre_o_modelo_discretizado():
    projeto = projetar({"fonte": "transferencia", "dominio": "discretizar", "periodo": 1, "numerador": [3, -2],
                        "denominador": [1, 1, 0], "forma": "controlavel", "objetivo": "seguidor",
                        "polosSeguidor": ip("0.5±0.2i, -0.1")})
    assert projeto["sistema"]["discreto"]
    seguidor = projeto["seguidor"]
    assert seguidor["viavel"]
    conferir_alocacao(seguidor["polosObtidos"], "0.5±0.2i, -0.1")
    perto(seguidor["ganhoEstatico"], 1, 1e-9)


def test_exercicio_4_questao_2_seguidor_possivel_com_os_quatro_polos():
    projeto = projetar({**matrizes([[1, 0, 2], [0, 1, 0], [2, 3, -1]], [[-1], [2], [0]], [[1, 0, 1]]),
                        "dominio": "discreto", "objetivo": "seguidor", "polosSeguidor": ip("0.5±0.5i, -0.5±0.5i")})
    seguidor = projeto["seguidor"]
    assert seguidor["viavel"]
    perto(seguidor["alocacao"]["controle"]["determinante"], -768, 1e-6)
    conferir_alocacao(seguidor["polosObtidos"], "0.5±0.5i, -0.5±0.5i", 1e-5)
    perto(seguidor["ganhoEstatico"], 1, 1e-9)


def test_exercicio_4_questao_1_seguidor_pela_secao_7_18():
    projeto = projetar({"fonte": "transferencia", "dominio": "discretizar", "periodo": 1, "numerador": [3, -2],
                        "denominador": [1, 1, 0], "forma": "controlavel", "objetivo": "seguidor",
                        "polosSeguidor": ip("0.5±0.2i, -0.1")})
    apostila = projeto["seguidor"]["apostila"]
    assert apostila["viavel"]
    e = math.exp(-1)
    assert np.allclose(apostila["aumentado"]["a"], [[1, 1 - e, e], [0, e, 1 - e], [0, 0, 0]], atol=1e-9)
    assert np.allclose(apostila["aumentado"]["b"], [[0], [0], [1]])
    assert np.allclose(apostila["k2"], [[2.1576, 1.5298]], atol=1e-4)
    perto(apostila["k1"], -0.2523, 1e-4)
    conferir_alocacao(apostila["polosObtidos"], "0.5±0.2i, -0.1", 1e-6)
    perto(apostila["ganhoEstatico"], 1, 1e-9)
    # o K̂ com o sinal da disciplina reproduz os números do gabarito, mas não aloca os polos
    assert np.allclose(apostila["k2Trocado"], [[-0.1576, 0.4702]], atol=1e-4)
    perto(apostila["k1Trocado"], 0.2523, 1e-4)
    assert max(abs(polo) for polo in apostila["polosTrocados"]) > 1


def test_seguidor_continuo_nao_usa_a_secao_7_18():
    projeto = projetar({**matrizes([[-2]], [[1]], [[1]]), "objetivo": "seguidor", "polosSeguidor": ip("-3, -4")})
    assert projeto["seguidor"]["apostila"] is None
