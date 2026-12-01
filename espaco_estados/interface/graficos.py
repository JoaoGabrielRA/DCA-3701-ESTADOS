"""Plano s ou z e gráficos temporais em matplotlib, com as mesmas camadas da versão web."""

import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from ..formatacao.numero import fixo  # noqa: E402

CORES = {
    "malhaAberta": "#d0342c",
    "alocado": "#12b0c8",
    "alocadoBorda": "#123c8c",
    "observador": "#e08b1a",
    "observadorBorda": "#8a5200",
    "resposta": "#2b6cd9",
    "valorFinal": "#46535f",
    "faixa": "#1f9d55",
    "limite": "#7b8794",
    "eixo": "#9aa5b1",
    "grade": "#e8edf3",
    "texto": "#16202b",
}

AMPLITUDE_MINIMA = 1
FATOR_MARGEM = 0.18
MARGEM_MINIMA = 0.5
EXTREMOS_DO_CIRCULO = [1 + 0j, -1 + 0j, 1j, -1j]

plt.rcParams.update({
    "font.size": 9,
    "axes.titlesize": 10,
    "axes.titleweight": "bold",
    "axes.edgecolor": "#c3ccd6",
    "axes.labelcolor": CORES["texto"],
    "xtick.color": "#46535f",
    "ytick.color": "#46535f",
    "legend.fontsize": 8,
    "legend.frameon": False,
    "svg.fonttype": "none",
})


def limites_brutos(pontos):
    if not pontos:
        return -1.0, 1.0, -1.0, 1.0
    x_min = min(p.real for p in pontos)
    x_max = max(p.real for p in pontos)
    modulo_imaginario = max(abs(p.imag) for p in pontos)
    amplitude = max(x_max - x_min, 2 * modulo_imaginario, AMPLITUDE_MINIMA)
    margem = max(MARGEM_MINIMA, FATOR_MARGEM * amplitude)
    limite_imaginario = max(modulo_imaginario + margem, (x_max - x_min) * 0.35, margem)
    return x_min - margem, x_max + margem, -limite_imaginario, limite_imaginario


class _Base:
    def __init__(self, largura, altura):
        self.fig, self.ax = plt.subplots(figsize=(largura, altura), dpi=110)
        self._legendas = set()

    def rotulo_de_legenda(self, texto):
        if not texto or texto in self._legendas:
            return "_nolegend_"
        self._legendas.add(texto)
        return texto

    def _finalizar_legenda(self, compacto):
        if compacto or not self._legendas:
            return
        self.ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3, handletextpad=0.5,
                       columnspacing=1.4)


class Plano(_Base):
    def __init__(self, pontos, titulo="", compacto=False, discreto=False):
        if discreto:
            pontos = list(pontos) + EXTREMOS_DO_CIRCULO
        x_min, x_max, y_min, y_max = limites_brutos(pontos)
        proporcao = (x_max - x_min) / (y_max - y_min)
        largura = 3.6 if compacto else 7.0
        altura = min(max(largura / proporcao, 2.6 if compacto else 3.4), 3.4 if compacto else 6.0)
        super().__init__(largura, altura + (0 if compacto else 0.6))
        self.compacto = compacto
        self.janela = (x_min, x_max, y_min, y_max)
        ax = self.ax
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.axhline(0, color=CORES["eixo"], linewidth=0.9, zorder=1)
        ax.axvline(0, color=CORES["eixo"], linewidth=0.9, zorder=1)
        ax.grid(True, color=CORES["grade"], linewidth=0.7, zorder=0)
        ax.set_axisbelow(True)
        if titulo:
            ax.set_title(titulo)
        if not compacto:
            ax.set_xlabel("Real (σ)")
            ax.set_ylabel("Imaginário (jω)")
        else:
            ax.tick_params(labelsize=7)

    def figura(self):
        self._finalizar_legenda(self.compacto)
        self.fig.tight_layout()
        # Mesma escala nos dois eixos: amplia a janela para a proporção da área do gráfico.
        caixa = self.ax.get_position()
        largura_fig, altura_fig = self.fig.get_size_inches()
        largura, altura = caixa.width * largura_fig, caixa.height * altura_fig
        x_min, x_max, y_min, y_max = self.janela
        escala = max((x_max - x_min) / largura, (y_max - y_min) / altura)
        cx, cy = (x_min + x_max) / 2, (y_min + y_max) / 2
        self.ax.set_xlim(cx - escala * largura / 2, cx + escala * largura / 2)
        self.ax.set_ylim(cy - escala * altura / 2, cy + escala * altura / 2)
        return self.fig


class GraficoTemporal(_Base):
    def __init__(self, duracao, minimo, maximo, titulo, eixos=("Tempo (s)", "Saída y(t)")):
        super().__init__(7.0, 4.3)
        inferior = min(0.0, minimo)
        superior = max(0.0, maximo)
        folga = max(superior - inferior, 1e-9) * 0.08
        self.janela = (0.0, duracao, inferior - folga, superior + folga)
        ax = self.ax
        ax.set_xlim(0, duracao)
        ax.set_ylim(inferior - folga, superior + folga)
        ax.grid(True, color=CORES["grade"], linewidth=0.7)
        ax.set_axisbelow(True)
        ax.axhline(0, color=CORES["eixo"], linewidth=0.9)
        ax.set_title(titulo)
        ax.set_xlabel(eixos[0])
        ax.set_ylabel(eixos[1])

    def figura(self):
        self._finalizar_legenda(False)
        self.fig.tight_layout()
        return self.fig


# Camadas do plano ------------------------------------------------------------

def desenhar_limite_de_estabilidade(plano, discreto):
    estilo = {"color": CORES["limite"], "linewidth": 1.3, "linestyle": (0, (6, 5)), "zorder": 2}
    if discreto:
        angulos = np.linspace(0, 2 * math.pi, 181)
        plano.ax.plot(np.cos(angulos), np.sin(angulos), **estilo,
                      label=plano.rotulo_de_legenda("Círculo unitário (limite de estabilidade)"))
    else:
        plano.ax.axvline(0, **estilo, label=plano.rotulo_de_legenda("Eixo imaginário (limite de estabilidade)"))


def desenhar_polos_abertos(plano, polos, legenda="Polos de malha aberta"):
    for polo in polos:
        plano.ax.plot([polo.real], [polo.imag], marker="x", markersize=8, markeredgewidth=2.2,
                      color=CORES["malhaAberta"], linestyle="none", zorder=5, label=plano.rotulo_de_legenda(legenda))


def desenhar_polos_alocados(plano, polos, legenda="Polos obtidos", cor=None, borda=None):
    for polo in polos:
        plano.ax.plot([polo.real], [polo.imag], marker="s", markersize=6.5, markerfacecolor=cor or CORES["alocado"],
                      markeredgecolor=borda or CORES["alocadoBorda"], markeredgewidth=1.2, linestyle="none",
                      zorder=8, label=plano.rotulo_de_legenda(legenda))


# Camadas do gráfico temporal -------------------------------------------------

def desenhar_resposta(grafico, simulacao, cor=None, legenda="y(t)"):
    cor = cor or CORES["resposta"]
    rotulo = grafico.rotulo_de_legenda(legenda)
    tempos, saidas = simulacao["tempos"], simulacao["saidas"]
    if not simulacao.get("discreta"):
        grafico.ax.plot(tempos, saidas, color=cor, linewidth=2.2, zorder=4, label=rotulo)
        return
    # Saída amostrada: degraus que seguram cada amostra até a seguinte.
    abscissas = np.append(tempos, grafico.janela[1])
    ordenadas = np.append(saidas, saidas[-1])
    grafico.ax.step(abscissas, ordenadas, where="post", color=cor, linewidth=2.0, zorder=4, label=rotulo)
    if len(tempos) <= 80:
        grafico.ax.plot(tempos, saidas, marker="o", markersize=3.2, color=cor, linestyle="none", zorder=5)


def desenhar_nivel(grafico, valor, cor, rotulo):
    grafico.ax.axhline(valor, color=cor, linewidth=1.2, linestyle=(0, (6, 5)), zorder=2,
                       label=grafico.rotulo_de_legenda(rotulo))


def desenhar_faixa(grafico, valor_final, faixa):
    desvio = abs(valor_final) * faixa
    rotulo = f"Faixa de ±{fixo(faixa * 100, 0)}%"
    for nivel in (valor_final - desvio, valor_final + desvio):
        grafico.ax.axhline(nivel, color=CORES["faixa"], linewidth=1.0, linestyle=(0, (2, 4)), zorder=2,
                           label=grafico.rotulo_de_legenda(rotulo))
