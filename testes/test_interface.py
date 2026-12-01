"""Monta o documento e o relatório de todas as questões, caçando exceção, None e NaN no texto."""

import os
import re
import sys

import matplotlib.pyplot as plt
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from espaco_estados.espaco.projeto import projetar
from espaco_estados.interface.exercicios import EXERCICIOS
from espaco_estados.interface.formulario import VALORES_PADRAO, campos_do_endereco, interpretar_formulario
from espaco_estados.interface.render_html import gerar_html
from espaco_estados.interface.resultado import documento_da_questao, montar_documento

QUESTOES = [(exercicio, questao) for exercicio in EXERCICIOS for questao in exercicio["questoes"]]
SUSPEITOS = re.compile(r"\bNone\b|\bnan\b|\binf\b|undefined", re.IGNORECASE)


def _textos(documento):
    for item in documento.itens:
        tipo = item[0]
        if tipo in ("paragrafo", "formula"):
            yield item[1]
        elif tipo == "aviso":
            yield item[2]
        elif tipo == "colunas":
            for celula in item[1]:
                yield from _textos(celula)
        elif tipo in ("secao", "enunciado"):
            yield item[1]
            yield from _textos(item[-1])


@pytest.mark.parametrize("exercicio,questao", QUESTOES, ids=[f"{e['nome']} {q['nome']}" for e, q in QUESTOES])
def test_questao_vira_documento_sem_lixo(exercicio, questao):
    leitura = interpretar_formulario(questao)
    assert "erro" not in leitura, leitura.get("erro")
    documento = montar_documento(projetar(leitura["entrada"]), {**questao, "exercicio": exercicio["nome"]})
    for texto in _textos(documento):
        assert not SUSPEITOS.search(texto), texto
    assert not any(item[0] == "aviso" and item[1] == "erro" and "Não foi possível" in item[2]
                   for item in documento.itens)
    plt.close("all")


@pytest.mark.parametrize("exercicio", EXERCICIOS, ids=[e["nome"] for e in EXERCICIOS])
def test_relatorio_da_lista(exercicio):
    html = gerar_html(exercicio["nome"], [documento_da_questao(exercicio, q) for q in exercicio["questoes"]])
    assert html.count('class="questao"') == len(exercicio["questoes"])
    assert "<svg" in html
    assert "João Gabriel R. de Azevedo" in html
    assert "Não foi possível" not in html


def test_formulario_recusa_polos_sem_conjugado():
    leitura = interpretar_formulario({**VALORES_PADRAO, "objetivo": "realimentacao", "polosK": "-1+1i, -2, -3"})
    assert "conjugado" in leitura["erro"]


def test_formulario_recusa_quantidade_errada_de_polos():
    leitura = interpretar_formulario({**VALORES_PADRAO, "objetivo": "seguidor", "polosSeguidor": "-1, -2, -3"})
    assert "São esperados 4" in leitura["erro"]


def test_formulario_aceita_b_em_linha_e_c_em_coluna():
    leitura = interpretar_formulario({**VALORES_PADRAO, "matrizB": "0 0 3", "matrizC": "1; 0; 0"})
    assert leitura["entrada"]["b"] == [[0], [0], [3]]
    assert leitura["entrada"]["c"] == [[1, 0, 0]]


def test_endereco_leva_so_os_campos_do_projeto():
    valores = {**VALORES_PADRAO, "dominio": "discretizar", "objetivo": "completo"}
    campos = campos_do_endereco(valores)
    assert set(campos) == {"dominio", "periodo", "fonte", "objetivo", "matrizA", "matrizB", "matrizC",
                           "polosK", "polosL"}
