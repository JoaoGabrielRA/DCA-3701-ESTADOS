"""Os passos do roteiro: cada um escreve num Documento a fórmula, a substituição e o resultado."""

import math

from ..espaco.dominio import modulo
from ..espaco.sistema import FORMAS
from ..formatacao.latex import complexo_latex, polinomio_latex, razao_latex
from ..formatacao.matriz import lista_de_polos_latex, matriz_latex, sistema_latex, tabela_latex
from ..formatacao.numero import fixo_latex, numero_latex
from . import graficos as G

N = numero_latex
ML = matriz_latex


# Peças da fórmula de Ackermann ----------------------------------------------

def _potencia_latex(expoente, nome_a="\\mathbf{A}"):
    if expoente == 0:
        return "\\mathbf{I}"
    if expoente == 1:
        return nome_a
    return f"{nome_a}^{{{expoente}}}"


def _seletor_linha(ordem):
    return "\\begin{bmatrix} " + " & ".join("1" if j == ordem - 1 else "0" for j in range(ordem)) + " \\end{bmatrix}"


def _polinomio_desejado(doc, polos, coeficientes, simbolo, dominio):
    variavel = dominio["variavel"]
    doc.paragrafo("**Polos pedidos:**")
    doc.formula(lista_de_polos_latex(polos, variavel))
    doc.paragrafo(f"O polinômio desejado é o produto dos fatores $({variavel} - {variavel}_i)$:")
    doc.formula(f"{simbolo}({variavel}) = {polinomio_latex(coeficientes, variavel)}")


def _matriz_do_polinomio(doc, avaliacao, simbolo, mostrar_potencias, dominio):
    variavel, nome_a = dominio["variavel"], dominio["simboloA"]
    termos = []
    for termo in avaliacao["termos"]:
        if abs(termo["coeficiente"]) <= 1e-12:
            continue
        unitario = abs(termo["coeficiente"] - 1) < 1e-12 and termo["expoente"] > 0
        coeficiente = "" if unitario else f"{N(termo['coeficiente'])}\\,"
        termos.append(f"{coeficiente}{_potencia_latex(termo['expoente'], nome_a)}")
    soma = " + ".join(termos).replace("+ -", "- ")

    doc.paragrafo(f"Substituindo ${variavel}$ por ${nome_a}$ no polinômio desejado (Cayley-Hamilton):")
    doc.formula(f"{simbolo}({nome_a}) = {soma}")
    if mostrar_potencias:
        for termo in avaliacao["termos"]:
            if termo["expoente"] >= 2:
                doc.formula(f"{_potencia_latex(termo['expoente'], nome_a)} = {ML(termo['potencia'])}")
    doc.formula(f"{simbolo}({nome_a}) = {ML(avaliacao['total'])}")


def _conferir_polinomio(doc, desejado, obtido):
    escala = max([1.0] + [abs(valor) for valor in desejado])
    desvio = max(abs(valor - (obtido[i] if i < len(obtido) else 0.0)) for i, valor in enumerate(desejado))
    if desvio < 1e-8 * escala:
        doc.aviso("sucesso", "O polinômio característico obtido é igual ao desejado: a alocação fechou e os polos "
                             "caíram onde se pediu.")
        return
    doc.aviso("atencao", f"O polinômio obtido difere do desejado em até ${N(desvio)}$ num coeficiente, o que indica "
                         "mal condicionamento numérico na inversa usada por Ackermann.")


# Passo: o sistema -------------------------------------------------------------

def _bloco_da_canonica(doc, sistema):
    nome = FORMAS[sistema["forma"]]["nome"]
    doc.paragrafo(f"Com $G(s)$ escrita com o denominador mônico, os coeficientes entram direto na {nome}:")
    doc.formula("G(s) = \\frac{\\beta_1 s^{n-1} + \\beta_2 s^{n-2} + \\dots + \\beta_n}"
                "{s^{n} + \\alpha_1 s^{n-1} + \\dots + \\alpha_n}")
    alfa = ", \\quad ".join(f"\\alpha_{{{i}}} = {N(v)}" for i, v in enumerate(sistema["alfa"], start=1))
    beta = ", \\quad ".join(f"\\beta_{{{i}}} = {N(v)}" for i, v in enumerate(sistema["beta"], start=1))
    doc.formula(f"n = {sistema['ordem']}, \\qquad {alfa}")
    doc.formula(beta)
    if abs(sistema["direto"]) > 1e-10:
        doc.aviso("informacao", f"O numerador tem o mesmo grau do denominador, então sai a parcela direta "
                                f"$D = {N(sistema['direto'])}$ e o resto, estritamente próprio, vira a canônica.")
    doc.separador()
    doc.paragrafo(f"**{nome[0].upper()}{nome[1:]}:**")
    doc.formula(sistema_latex(sistema))


def passo_sistema(doc, projeto):
    sistema, transferencia, dominio = projeto["sistema"], projeto["transferencia"], projeto["dominio"]
    discretizado = sistema["discretizacao"] is not None
    como_entrou = {**sistema, **sistema["discretizacao"]["continuo"], "discreto": False} if discretizado else sistema

    if sistema["origem"] == "transferencia":
        doc.paragrafo("**Função de transferência dada:**")
        doc.formula(f"G(s) = {razao_latex(sistema['entrada']['numerador'], sistema['entrada']['denominador'])}")
        doc.separador()
        _bloco_da_canonica(doc, como_entrou)
    else:
        doc.paragrafo("**Matrizes informadas:**")
        doc.formula(sistema_latex(como_entrou))
        if discretizado:
            doc.formula("\\dot{\\mathbf{x}}(t) = \\mathbf{A}\\mathbf{x}(t) + \\mathbf{B}u(t), \\qquad "
                        "y(t) = \\mathbf{C}\\mathbf{x}(t)")
        else:
            doc.formula(f"{dominio['equacao']}, \\qquad {dominio['saida']}")

    if discretizado:
        return

    variavel, nome_a, nome_b = dominio["variavel"], dominio["simboloA"], dominio["simboloB"]
    nome_da_funcao = "G(z)" if dominio["discreto"] else "G(s)"
    direto = " + D" if abs(sistema["direto"]) > 1e-10 else ""
    doc.separador()
    doc.paragrafo(f"Conferindo pelo caminho inverso, ${nome_da_funcao} = \\mathbf{{C}}({variavel}\\mathbf{{I}} "
                  f"- {nome_a})^{{-1}}{nome_b}{direto}$:")
    doc.formula(f"{nome_da_funcao} = "
                f"{razao_latex(transferencia['numerador'], transferencia['denominador'], variavel)}")
    doc.paragrafo(f"O polinômio do denominador, ${polinomio_latex(transferencia['denominador'], variavel)}$, é o "
                  "próprio polinômio característico tratado no passo seguinte.")


# Passo: discretização -----------------------------------------------------------

def passo_discretizacao(doc, projeto):
    sistema = projeto["sistema"]
    discretizacao = sistema["discretizacao"]
    continuo = discretizacao["continuo"]

    doc.paragrafo("O sistema foi dado em tempo contínuo e precisa virar $\\mathbf{x}(k+1) = \\mathbf{G}\\mathbf{x}(k) "
                  f"+ \\mathbf{{H}}u(k)$, com período de amostragem $T = {N(discretizacao['periodo'])}$ s.")
    doc.formula(f"\\mathbf{{A}} = {ML(continuo['a'])}, \\qquad \\mathbf{{B}} = {ML(continuo['b'])}")
    doc.separador()
    doc.paragrafo("Com o segurador de ordem zero, as duas matrizes saem das integrais da folha de fórmulas:")
    doc.formula("\\mathbf{G}(T) = e^{\\mathbf{A}T}, \\qquad "
                "\\mathbf{H}(T) = \\left( \\int_{0}^{T} e^{\\mathbf{A}t}\\,dt \\right)\\mathbf{B}")
    doc.separador()
    doc.paragrafo("As duas são obtidas de uma vez empilhando $\\mathbf{A}$ e $\\mathbf{B}$ numa matriz aumentada e "
                  "exponenciando. O bloco de cima dá exatamente $\\mathbf{G}$ e $\\mathbf{H}$, e esse caminho não "
                  "exige inverter $\\mathbf{A}$, o que importa quando o sistema tem integrador:")
    doc.formula("\\exp\\left( \\begin{bmatrix} \\mathbf{A} & \\mathbf{B} \\\\ \\mathbf{0} & 0 \\end{bmatrix} T \\right)"
                " = \\begin{bmatrix} \\mathbf{G} & \\mathbf{H} \\\\ \\mathbf{0} & 1 \\end{bmatrix}")
    doc.formula("\\begin{bmatrix} \\mathbf{A} & \\mathbf{B} \\\\ \\mathbf{0} & 0 \\end{bmatrix} T = "
                f"{ML(discretizacao['aumentada'])}")
    doc.formula(f"\\exp(\\cdot) = {ML(discretizacao['exponencial'])}")
    doc.separador()
    doc.paragrafo("**Sistema discreto equivalente:**")
    doc.formula(sistema_latex(sistema))
    doc.formula("\\mathbf{x}(k+1) = \\mathbf{G}\\mathbf{x}(k) + \\mathbf{H}u(k), \\qquad y(k) = \\mathbf{C}\\mathbf{x}(k)")
    doc.aviso("informacao", f"Daqui em diante tudo corre no plano $z$: a matriz $\\mathbf{{G}}$ de ordem "
                            f"{sistema['ordem']} faz o papel de $\\mathbf{{A}}$, e $\\mathbf{{H}}$ o de $\\mathbf{{B}}$. "
                            "A estabilidade passa a ser medida pelo círculo unitário, não mais pelo eixo imaginário.")


# Passo: polinômio característico ----------------------------------------------

def _veredito(doc, analise, discreto):
    if analise["estavel"]:
        texto = ("Todas as raízes têm módulo menor que 1, ou seja, estão dentro do círculo unitário, "
                 if discreto else "Todas as raízes têm parte real negativa, ")
        doc.aviso("sucesso", texto + "então **o sistema é estável**.")
        return
    if analise["marginal"]:
        onde = ("Há raiz sobre o círculo unitário ($|z| = 1$) e nenhuma fora dele"
                if discreto else "Há raiz sobre o eixo $j\\omega$ e nenhuma à direita")
        doc.aviso("atencao", f"{onde}: **o sistema é marginalmente estável**, não assintoticamente estável.")
        return
    if discreto:
        fora = [polo for polo in analise["polos"] if modulo(polo) > 1]
        detalhe = f"fora do círculo unitário (a maior em $|z| = {fixo_latex(max(map(modulo, fora)), 4)}$)"
    else:
        fora = [polo for polo in analise["polos"] if polo.real > 0]
        detalhe = ("com parte real positiva (a maior em "
                   f"$\\operatorname{{Re}} = {fixo_latex(max(polo.real for polo in fora), 4)}$)")
    plural = len(fora) > 1
    doc.aviso("erro", f"Existe{'m' if plural else ''} {len(fora)} raiz{'es' if plural else ''} {detalhe}, "
                      "então **o sistema é instável**.")


def passo_caracteristico(doc, projeto):
    analise = projeto["analise"]["estabilidade"]
    dominio = projeto["dominio"]
    discreto, variavel, nome_a = dominio["discreto"], dominio["variavel"], dominio["simboloA"]
    classes = {"estavel": dominio["regiaoEstavel"], "instavel": dominio["regiaoInstavel"],
               "marginal": dominio["regiaoMarginal"]}

    doc.paragrafo(f"O polinômio característico é $\\det({variavel}\\mathbf{{I}} - {nome_a})$.")
    doc.paragrafo("Os coeficientes saem por Faddeev-LeVerrier, que só usa produtos e traços de matrizes: "
                  f"$\\mathbf{{M}}_1 = \\mathbf{{I}}$, $a_k = -\\dfrac{{1}}{{k}}\\operatorname{{tr}}({nome_a}\\mathbf{{M}}_k)$ "
                  f"e $\\mathbf{{M}}_{{k+1}} = {nome_a}\\mathbf{{M}}_k + a_k\\mathbf{{I}}$.")
    compacto = projeto["sistema"]["ordem"] <= 4
    for passo in analise["passos"]:
        k = passo["ordem"]
        esquerda = (f"{nome_a}\\mathbf{{M}}_{{{k}}} = {ML(passo['matriz'])}" if compacto
                    else f"\\operatorname{{tr}}({nome_a}\\mathbf{{M}}_{{{k}}})")
        doc.formula(f"{esquerda} \\;\\Rightarrow\\; a_{{{k}}} = -\\frac{{{N(passo['traco'])}}}{{{k}}} "
                    f"= {N(passo['coeficiente'])}")

    doc.separador()
    doc.paragrafo("**Polinômio característico:**")
    doc.formula(f"\\det({variavel}\\mathbf{{I}} - {nome_a}) = {polinomio_latex(analise['coeficientes'], variavel)}")

    doc.separador()
    doc.paragrafo("**Raízes, que são os polos do sistema em malha aberta:**")
    if discreto:
        cabecalho = ["\\text{Polo}", "\\text{Valor}", "|z|", "\\text{Posição}"]
        linhas = [[f"z_{{{i}}}", complexo_latex(polo, 4), fixo_latex(modulo(polo), 4), classes[classe]]
                  for i, (polo, classe) in enumerate(zip(analise["polos"], analise["classes"]), start=1)]
    else:
        cabecalho = ["\\text{Polo}", "\\text{Valor}", "\\text{Posição}"]
        linhas = [[f"s_{{{i}}}", complexo_latex(polo, 4), classes[classe]]
                  for i, (polo, classe) in enumerate(zip(analise["polos"], analise["classes"]), start=1)]
    doc.formula(tabela_latex(cabecalho, linhas))

    if discreto:
        doc.paragrafo("No plano $z$ o limite de estabilidade é o círculo unitário: o sistema é estável quando "
                      "todos os polos têm $|z| < 1$.")
    _veredito(doc, analise, discreto)


# Passos: controlabilidade e observabilidade -----------------------------------

def _rotulo_da_coluna(indice, nome_a, nome_b):
    if indice == 0:
        return nome_b
    if indice == 1:
        return f"{nome_a}{nome_b}"
    return f"{nome_a}^{{{indice}}}{nome_b}"


def _rotulo_da_linha(indice, nome_a):
    if indice == 0:
        return "\\mathbf{C}"
    if indice == 1:
        return f"\\mathbf{{C}}{nome_a}"
    return f"\\mathbf{{C}}{nome_a}^{{{indice}}}"


def passo_controlabilidade(doc, projeto):
    controle = projeto["analise"]["controlabilidade"]
    ordem = controle["ordem"]
    nome_a, nome_b = projeto["dominio"]["simboloA"], projeto["dominio"]["simboloB"]

    doc.paragrafo(f"A matriz de controlabilidade empilha as colunas ${nome_a}^k{nome_b}$:")
    rotulos = " & ".join(_rotulo_da_coluna(i, nome_a, nome_b) for i in range(len(controle["partes"])))
    doc.formula(f"\\mathbf{{U}} = \\begin{{bmatrix}} {rotulos} \\end{{bmatrix}}")
    for i in range(1, len(controle["partes"])):
        doc.formula(f"{_rotulo_da_coluna(i, nome_a, nome_b)} = {nome_a}\\cdot {_rotulo_da_coluna(i - 1, nome_a, nome_b)} "
                    f"= {ML(controle['partes'][i])}")

    doc.separador()
    doc.formula(f"\\mathbf{{U}} = {ML(controle['matriz'])}")
    doc.formula(f"\\det \\mathbf{{U}} = {N(controle['determinante'])}, \\qquad "
                f"\\operatorname{{posto}}(\\mathbf{{U}}) = {controle['posto']} \\;\\text{{de}}\\; {ordem}")
    if controle["completa"]:
        doc.aviso("sucesso", "O posto é completo ($\\det \\mathbf{U} \\ne 0$), então **o sistema é controlável** e "
                             "os polos de malha fechada podem ser colocados onde se quiser pela realimentação de estados.")
        doc.separador()
        doc.paragrafo("A inversa, que Ackermann usa no passo da realimentação:")
        doc.formula(f"\\mathbf{{U}}^{{-1}} = {ML(controle['inversa'])}")
    else:
        doc.aviso("erro", f"O posto é {controle['posto']}, menor que a ordem {ordem} ($\\det \\mathbf{{U}} = 0$), "
                          "então **o sistema não é controlável**: existe uma parte do estado que a entrada não alcança.")


def passo_observabilidade(doc, projeto):
    observacao = projeto["analise"]["observabilidade"]
    ordem = observacao["ordem"]
    nome_a = projeto["dominio"]["simboloA"]

    doc.paragrafo(f"A matriz de observabilidade empilha as linhas $\\mathbf{{C}}{nome_a}^k$:")
    rotulos = " \\\\ ".join(_rotulo_da_linha(i, nome_a) for i in range(len(observacao["partes"])))
    doc.formula(f"\\mathbf{{V}} = \\begin{{bmatrix}} {rotulos} \\end{{bmatrix}}")
    for i in range(1, len(observacao["partes"])):
        doc.formula(f"{_rotulo_da_linha(i, nome_a)} = {_rotulo_da_linha(i - 1, nome_a)}\\cdot {nome_a} "
                    f"= {ML(observacao['partes'][i])}")

    doc.separador()
    doc.formula(f"\\mathbf{{V}} = {ML(observacao['matriz'])}")
    doc.formula(f"\\det \\mathbf{{V}} = {N(observacao['determinante'])}, \\qquad "
                f"\\operatorname{{posto}}(\\mathbf{{V}}) = {observacao['posto']} \\;\\text{{de}}\\; {ordem}")
    if observacao["completa"]:
        doc.aviso("sucesso", "O posto é completo ($\\det \\mathbf{V} \\ne 0$), então **o sistema é observável** e o "
                             "estado inteiro pode ser reconstruído a partir da saída.")
        doc.separador()
        doc.paragrafo("A inversa, que Ackermann usa no passo do observador:")
        doc.formula(f"\\mathbf{{V}}^{{-1}} = {ML(observacao['inversa'])}")
    else:
        doc.aviso("erro", f"O posto é {observacao['posto']}, menor que a ordem {ordem} ($\\det \\mathbf{{V}} = 0$), "
                          "então **o sistema não é observável**: há estado que não aparece na saída.")


# Passo: realimentação de estados ----------------------------------------------

def passo_realimentacao(doc, projeto):
    realimentacao, dominio = projeto["realimentacao"], projeto["dominio"]
    if not realimentacao["viavel"]:
        doc.aviso("erro", realimentacao["motivo"])
        doc.paragrafo("Sem controlabilidade completa, $\\mathbf{U}^{-1}$ não existe e a fórmula de Ackermann não se "
                      "aplica. Só os modos controláveis poderiam ser movidos.")
        return

    ordem = projeto["sistema"]["ordem"]
    nome_a, nome_b, variavel = dominio["simboloA"], dominio["simboloB"], dominio["variavel"]
    seletor = _seletor_linha(ordem)
    em_k = "(k)" if dominio["discreto"] else ""

    doc.paragrafo(f"Com ${dominio['realimentacao']}$, a malha fechada vira "
                  f"${dominio['estado']} = ({nome_a} + {nome_b}\\mathbf{{K}})\\mathbf{{x}}{em_k}$, e o ganho sai de:")
    doc.formula(f"\\mathbf{{K}} = -{seletor}\\,\\mathbf{{U}}^{{-1}} q_c({nome_a})")
    doc.separador()
    _polinomio_desejado(doc, realimentacao["polosDesejados"], realimentacao["desejado"], "q_c", dominio)
    doc.separador()
    _matriz_do_polinomio(doc, realimentacao["avaliacao"], "q_c", ordem <= 4, dominio)
    doc.separador()
    doc.paragrafo("Juntando as parcelas:")
    doc.formula(f"{seletor}\\,\\mathbf{{U}}^{{-1}} = {ML(realimentacao['intermediaria'])}")
    doc.formula(f"\\mathbf{{K}} = -{ML(realimentacao['intermediaria'])} \\cdot {ML(realimentacao['avaliacao']['total'])} "
                f"= {ML(realimentacao['ganho'])}")
    doc.aviso("sucesso", f"**Ganho de realimentação:** $\\mathbf{{K}} = {ML(realimentacao['ganho'])}$, "
                         "para $u = \\mathbf{K}\\mathbf{x}$.")
    doc.paragrafo("Na convenção $u = -\\mathbf{K}\\mathbf{x}$, usada por boa parte da bibliografia, o mesmo projeto dá "
                  f"$\\mathbf{{K}} = {ML(realimentacao['ganhoNegativo'])}$.")
    doc.separador()
    doc.paragrafo("**Malha fechada:**")
    doc.formula(f"{nome_a} + {nome_b}\\mathbf{{K}} = {ML(realimentacao['malhaFechada'])}")
    doc.formula(f"\\det\\left({variavel}\\mathbf{{I}} - ({nome_a} + {nome_b}\\mathbf{{K}})\\right) = "
                f"{polinomio_latex(realimentacao['caracteristicoObtido'], variavel)}")
    doc.formula(lista_de_polos_latex(realimentacao["polosObtidos"], variavel))
    _conferir_polinomio(doc, realimentacao["desejado"], realimentacao["caracteristicoObtido"])


# Passo: observador ----------------------------------------------------------------

def passo_observador(doc, projeto):
    observador, dominio = projeto["observador"], projeto["dominio"]
    if not observador["viavel"]:
        doc.aviso("erro", observador["motivo"])
        doc.paragrafo("Sem observabilidade completa, $\\mathbf{V}^{-1}$ não existe e a fórmula de Ackermann não se "
                      "aplica.")
        return

    ordem = projeto["sistema"]["ordem"]
    nome_a, nome_b, variavel = dominio["simboloA"], dominio["simboloB"], dominio["variavel"]
    discreto = dominio["discreto"]
    seletor = _seletor_linha(ordem) + "^{\\mathsf{T}}"
    estimado = "\\tilde{\\mathbf{x}}(k+1)" if discreto else "\\dot{\\tilde{\\mathbf{x}}}"
    erro = "\\mathbf{e}(k+1)" if discreto else "\\dot{\\mathbf{e}}"
    em_k = "(k)" if discreto else ""

    doc.paragrafo(f"O observador reconstrói o estado com ${estimado} = {nome_a}\\tilde{{\\mathbf{{x}}}}{em_k} + "
                  f"{nome_b}u{em_k} + \\mathbf{{L}}(y{em_k} - \\mathbf{{C}}\\tilde{{\\mathbf{{x}}}}{em_k})$. O erro "
                  f"$\\mathbf{{e}} = \\mathbf{{x}} - \\tilde{{\\mathbf{{x}}}}$ segue "
                  f"${erro} = ({nome_a} - \\mathbf{{L}}\\mathbf{{C}})\\mathbf{{e}}{em_k}$, então os polos pedidos são "
                  f"os de ${nome_a} - \\mathbf{{L}}\\mathbf{{C}}$:")
    doc.formula(f"\\mathbf{{L}} = q_o({nome_a})\\,\\mathbf{{V}}^{{-1}} {seletor}")
    doc.separador()
    _polinomio_desejado(doc, observador["polosDesejados"], observador["desejado"], "q_o", dominio)
    doc.separador()
    _matriz_do_polinomio(doc, observador["avaliacao"], "q_o", ordem <= 4, dominio)
    doc.separador()
    doc.paragrafo("Juntando as parcelas:")
    doc.formula(f"\\mathbf{{V}}^{{-1}}{seletor} = {ML(observador['intermediaria'])}")
    doc.formula(f"\\mathbf{{L}} = {ML(observador['avaliacao']['total'])} \\cdot {ML(observador['intermediaria'])} "
                f"= {ML(observador['ganho'])}")
    doc.aviso("sucesso", f"**Ganho do observador:** $\\mathbf{{L}} = {ML(observador['ganho'])}$.")
    doc.separador()
    doc.paragrafo("**Dinâmica do erro de estimação:**")
    doc.formula(f"{nome_a} - \\mathbf{{L}}\\mathbf{{C}} = {ML(observador['erro'])}")
    doc.formula(f"\\det\\left({variavel}\\mathbf{{I}} - ({nome_a} - \\mathbf{{L}}\\mathbf{{C}})\\right) = "
                f"{polinomio_latex(observador['caracteristicoObtido'], variavel)}")
    doc.formula(lista_de_polos_latex(observador["polosObtidos"], variavel))
    _conferir_polinomio(doc, observador["desejado"], observador["caracteristicoObtido"])


# Passo: seguidor de referência -------------------------------------------------

def passo_seguidor(doc, projeto):
    seguidor, dominio = projeto["seguidor"], projeto["dominio"]
    ordem = projeto["sistema"]["ordem"]
    nome_a, nome_b, variavel = dominio["simboloA"], dominio["simboloB"], dominio["variavel"]
    discreto = dominio["discreto"]
    canto = "1" if discreto else "0"

    integrador = ("$\\xi(k+1) = \\xi(k) + r(k) - y(k)$, um acumulador" if discreto
                  else "$\\dot{\\xi} = r - y = r - \\mathbf{C}\\mathbf{x}$")
    doc.paragrafo(f"Para o erro em regime ir a zero no degrau, entra um integrador do erro, {integrador}, e o estado "
                  "aumentado passa a ser $\\hat{\\mathbf{x}} = \\begin{bmatrix} \\mathbf{x} \\\\ \\xi \\end{bmatrix}$:")
    doc.formula(f"\\hat{{{nome_a}}} = \\begin{{bmatrix}} {nome_a} & \\mathbf{{0}} \\\\ -\\mathbf{{C}} & {canto} "
                f"\\end{{bmatrix}}, \\qquad \\hat{{{nome_b}}} = \\begin{{bmatrix}} {nome_b} \\\\ 0 \\end{{bmatrix}}, "
                f"\\qquad {nome_b}_r = \\begin{{bmatrix}} \\mathbf{{0}} \\\\ 1 \\end{{bmatrix}}")
    if discreto:
        doc.paragrafo("O canto vale 1, não 0: no tempo discreto o integrador do erro é um acumulador, que carrega o "
                      "próprio valor de uma amostra para a seguinte.")
    doc.formula(f"\\hat{{{nome_a}}} = {ML(seguidor['aumentado']['a'])}, \\qquad "
                f"\\hat{{{nome_b}}} = {ML(seguidor['aumentado']['b'])}")

    if not seguidor["viavel"]:
        doc.aviso("erro", seguidor["motivo"])
        controle = (seguidor.get("alocacao") or {}).get("controle")
        if controle:
            doc.formula(f"\\hat{{\\mathbf{{U}}}} = {ML(controle['matriz'])}, \\qquad "
                        f"\\det \\hat{{\\mathbf{{U}}}} = {N(controle['determinante'])}")
            doc.paragrafo(f"O sistema aumentado é controlável quando $\\begin{{bmatrix}} {nome_a} & {nome_b} \\\\ "
                          f"-\\mathbf{{C}} & {canto} \\end{{bmatrix}}$ é não singular, o que exige, entre outras "
                          f"coisas, que $G({variavel})$ não tenha zero na origem.")
        return

    alocacao = seguidor["alocacao"]
    doc.separador()
    doc.formula(f"\\hat{{\\mathbf{{U}}}} = {ML(alocacao['controle']['matriz'])}, \\qquad "
                f"\\det \\hat{{\\mathbf{{U}}}} = {N(alocacao['controle']['determinante'])} \\ne 0")
    doc.paragrafo("O par aumentado é controlável, então os $n + 1$ polos podem ser alocados.")
    doc.separador()
    _polinomio_desejado(doc, seguidor["polosDesejados"], alocacao["desejado"], "q", dominio)
    doc.separador()
    _matriz_do_polinomio(doc, alocacao["avaliacao"], "q", ordem + 1 <= 4, dominio)
    doc.separador()
    doc.paragrafo("Ackermann sobre o par aumentado:")
    doc.formula(f"\\hat{{\\mathbf{{K}}}} = -{_seletor_linha(ordem + 1)}\\,\\hat{{\\mathbf{{U}}}}^{{-1}} q(\\hat{{{nome_a}}})")
    doc.formula(f"\\hat{{\\mathbf{{K}}}} = {ML(seguidor['ganhoCompleto'])}")
    doc.separador()
    doc.paragrafo("Separando a parte de estados e o ganho do integrador:")
    doc.formula(f"\\mathbf{{K}} = {ML(seguidor['ganhoEstados'])}, \\qquad k_I = {N(seguidor['ganhoIntegral'])}")
    doc.formula("u(k) = \\mathbf{K}\\mathbf{x}(k) + k_I\\,\\xi(k), \\qquad \\xi(k+1) = \\xi(k) + r(k) - y(k)"
                if discreto else "u(t) = \\mathbf{K}\\mathbf{x}(t) + k_I\\,\\xi(t), \\qquad \\dot{\\xi} = r - y")
    doc.aviso("sucesso", f"**Lei de controle:** $u = {ML(seguidor['ganhoEstados'])}\\mathbf{{x}} + "
                         f"{N(seguidor['ganhoIntegral'])}\\,\\xi$.")
    doc.separador()
    doc.paragrafo("**Malha fechada do seguidor:**")
    doc.formula(f"\\hat{{{nome_a}}} + \\hat{{{nome_b}}}\\hat{{\\mathbf{{K}}}} = {ML(seguidor['malhaFechada'])}")
    doc.formula(f"\\det({variavel}\\mathbf{{I}} - \\ldots) = {polinomio_latex(alocacao['caracteristicoObtido'], variavel)}")
    doc.formula(lista_de_polos_latex(seguidor["polosObtidos"], variavel))
    _conferir_polinomio(doc, alocacao["desejado"], alocacao["caracteristicoObtido"])

    if seguidor["ganhoEstatico"] is not None:
        fechada = f"\\hat{{{nome_a}}} + \\hat{{{nome_b}}}\\hat{{\\mathbf{{K}}}}"
        nucleo = (f"\\left(\\mathbf{{I}} - ({fechada})\\right)^{{-1}}" if discreto
                  else f"\\left(-({fechada})\\right)^{{-1}}")
        ganho = fixo_latex(seguidor["ganhoEstatico"], 6)
        doc.formula(f"\\frac{{y(\\infty)}}{{r}} = \\hat{{\\mathbf{{C}}}}{nucleo}{nome_b}_r = {ganho}")
        doc.aviso("sucesso" if abs(seguidor["ganhoEstatico"] - 1) < 1e-6 else "atencao",
                  f"O ganho estático vale ${ganho}$: o integrador zera o erro de regime para a entrada em degrau, "
                  "sem precisar de ganho de pré-alimentação.")

    if seguidor.get("apostila"):
        doc.separador()
        doc.paragrafo("**Pela seção 7.18 da apostila: estado aumentado com $u(k)$**")
        _bloco_da_apostila(doc, seguidor["apostila"], projeto["sistema"]["ordem"], dominio)


def _bloco_da_apostila(doc, apostila, ordem, dominio):
    variavel = dominio["variavel"]
    doc.paragrafo("A apostila monta o seguidor discreto de outro jeito: com $v(k) = v(k-1) + r(k) - y(k)$ e "
                  "$u(k) = -\\mathbf{k}_2\\mathbf{x}(k) + k_1 v(k)$, o terceiro estado passa a ser o próprio controle, "
                  "$\\hat{\\xi}(k) = \\begin{bmatrix} \\mathbf{x}_e(k) \\\\ u_e(k) \\end{bmatrix}$, e o par aumentado "
                  "fica:")
    doc.formula("\\hat{\\mathbf{G}} = \\begin{bmatrix} \\mathbf{G} & \\mathbf{H} \\\\ \\mathbf{0} & 0 \\end{bmatrix}, "
                "\\qquad \\hat{\\mathbf{H}} = \\begin{bmatrix} \\mathbf{0} \\\\ 1 \\end{bmatrix}")
    doc.formula(f"\\hat{{\\mathbf{{G}}}} = {ML(apostila['aumentado']['a'])}, \\qquad "
                f"\\hat{{\\mathbf{{H}}}} = {ML(apostila['aumentado']['b'])}")
    if not apostila["viavel"]:
        doc.aviso("erro", apostila["motivo"])
        return

    alocacao = apostila["alocacao"]
    doc.separador()
    doc.formula(f"\\hat{{\\mathbf{{W}}}}_c = {ML(alocacao['controle']['matriz'])}, \\qquad "
                f"\\det \\hat{{\\mathbf{{W}}}}_c = {N(alocacao['controle']['determinante'])} \\ne 0")
    doc.formula(f"q_c({variavel}) = {polinomio_latex(alocacao['desejado'], variavel)}")
    doc.formula(f"q_c(\\hat{{\\mathbf{{G}}}}) = {ML(alocacao['avaliacao']['total'])}")
    doc.paragrafo("Ackermann como na apostila, com $w(k) = -\\hat{\\mathbf{K}}\\hat{\\xi}(k)$:")
    doc.formula(f"\\hat{{\\mathbf{{K}}}} = {_seletor_linha(ordem + 1)}\\,\\hat{{\\mathbf{{W}}}}_c^{{-1}} "
                f"q_c(\\hat{{\\mathbf{{G}}}}) = {ML(apostila['ganhoAumentado'])}")
    doc.separador()
    doc.paragrafo("Os ganhos saem de (7.48):")
    doc.formula("[\\mathbf{k}_2 \\;\\; k_1] = \\left(\\hat{\\mathbf{K}} + [\\mathbf{0} \\;\\; 1]\\right)"
                "\\begin{bmatrix} \\mathbf{G} - \\mathbf{I} & \\mathbf{H} \\\\ \\mathbf{CG} & \\mathbf{CH} "
                "\\end{bmatrix}^{-1}")
    doc.formula(f"\\begin{{bmatrix}} \\mathbf{{G}} - \\mathbf{{I}} & \\mathbf{{H}} \\\\ \\mathbf{{CG}} & "
                f"\\mathbf{{CH}} \\end{{bmatrix}} = {ML(apostila['juncao'])}, \\qquad (\\cdot)^{{-1}} = "
                f"{ML(apostila['juncaoInversa'])}")
    doc.formula(f"\\mathbf{{k}}_2 = {ML(apostila['k2'])}, \\qquad k_1 = {N(apostila['k1'])}")
    sinal = "-" if apostila["k1"] < 0 else "+"
    doc.aviso("sucesso", f"**Lei de controle (7.44):** $u(k) = -{ML(apostila['k2'])}\\mathbf{{x}}(k) {sinal} "
                         f"{N(abs(apostila['k1']))}\\,v(k)$.")
    doc.paragrafo("Conferência pela matriz dinâmica de (7.46):")
    doc.formula(f"\\begin{{bmatrix}} \\mathbf{{G}} & \\mathbf{{H}} \\\\ \\mathbf{{k}}_2 - \\mathbf{{k}}_2\\mathbf{{G}} "
                f"- k_1\\mathbf{{CG}} & 1 - \\mathbf{{k}}_2\\mathbf{{H}} - k_1\\mathbf{{CH}} \\end{{bmatrix}} = "
                f"{ML(apostila['malhaFechada'])}")
    doc.formula(lista_de_polos_latex(apostila["polosObtidos"], variavel))
    if apostila["ganhoEstatico"] is not None:
        doc.formula(f"\\frac{{y(\\infty)}}{{r}} = {fixo_latex(apostila['ganhoEstatico'], 6)}")

    doc.separador()
    doc.paragrafo("**Cuidado com o sinal de $\\hat{\\mathbf{K}}$.** Se em (7.48) entrar o $\\hat{\\mathbf{K}}$ da convenção "
                  "$u = \\mathbf{K}\\mathbf{x}$ da disciplina, $-[0 \\; \\dots \\; 1]\\hat{\\mathbf{W}}_c^{-1}"
                  "q_c(\\hat{\\mathbf{G}})$, os ganhos saem:")
    doc.formula(f"\\mathbf{{k}}_2 = {ML(apostila['k2Trocado'])}, \\qquad k_1 = {N(apostila['k1Trocado'])}")
    doc.formula(lista_de_polos_latex(apostila["polosTrocados"], variavel))
    doc.aviso("atencao", "Com esses ganhos a matriz de (7.46) não tem os polos pedidos. A fórmula (7.48) foi deduzida "
                         "para $w(k) = -\\hat{\\mathbf{K}}\\hat{\\xi}(k)$, então o $\\hat{\\mathbf{K}}$ que entra nela é o "
                         "da apostila, sem o sinal de menos.")


# Passo: verificação no tempo ----------------------------------------------------

def _tempo_latex(valor):
    if valor is None:
        return "\\text{sem pico}"
    if not math.isfinite(valor):
        return "\\text{não acomoda}"
    return f"{fixo_latex(valor, 3)}\\,\\text{{s}}"


def _tabela_de_metricas(doc, metricas):
    if metricas is None:
        return
    doc.formula(tabela_latex(["\\text{Grandeza}", "\\text{Simulado}"], [
        ["M_P", f"{fixo_latex(metricas['sobressinal'], 2)}\\%"],
        ["t_p", _tempo_latex(metricas["tempoDePico"])],
        ["t_s(2\\%)", _tempo_latex(metricas["acomodacao2"])],
        ["t_s(5\\%)", _tempo_latex(metricas["acomodacao5"])],
        ["y(\\infty)", fixo_latex(metricas["valorFinal"], 4)],
    ]))


def _eixo_do_tempo(dominio):
    return "Amostra k" if dominio["discreto"] and not dominio["temPeriodo"] else "Tempo (s)"


def _grafico_do_degrau(doc, resposta, titulo, dominio, criterio=2):
    simulacao = resposta["simulacao"]
    saidas = simulacao["saidas"]
    eixos = (_eixo_do_tempo(dominio), "Saída y(k)" if dominio["discreto"] else "Saída y(t)")
    grafico = G.GraficoTemporal(simulacao["duracao"], float(saidas.min()), float(saidas.max()), titulo, eixos)
    metricas = resposta.get("metricas")
    final = metricas["valorFinal"] if metricas else resposta.get("ganhoEstatico")
    if final is not None and math.isfinite(final) and abs(final) > 1e-12:
        G.desenhar_faixa(grafico, final, criterio / 100)
        G.desenhar_nivel(grafico, final, G.CORES["valorFinal"], "Valor final")
    G.desenhar_resposta(grafico, simulacao, legenda="y(k)" if dominio["discreto"] else "y(t)")
    doc.figura(grafico.figura())


def _bloco_da_realimentacao(doc, projeto):
    resposta, dominio = projeto["resposta"], projeto["dominio"]
    nome_a, nome_b = dominio["simboloA"], dominio["simboloB"]
    if dominio["discreto"]:
        doc.paragrafo(f"Resposta ao degrau de $\\mathbf{{x}}(k+1) = ({nome_a} + {nome_b}\\mathbf{{K}})\\mathbf{{x}}(k) + "
                      f"{nome_b}r(k)$, com $y(k) = \\mathbf{{C}}\\mathbf{{x}}(k)$, iterada amostra a amostra.")
    else:
        doc.paragrafo(f"Resposta ao degrau de $\\dot{{\\mathbf{{x}}}} = ({nome_a} + {nome_b}\\mathbf{{K}})\\mathbf{{x}} + "
                      f"{nome_b}r$, com $y = \\mathbf{{C}}\\mathbf{{x}}$, simulada em espaço de estados.")
    ganho = resposta["ganhoEstatico"]
    if ganho is not None:
        doc.formula(f"y(\\infty) = {fixo_latex(ganho, 4)}")
        if abs(ganho - 1) > 1e-3:
            doc.aviso("informacao", "A realimentação de estados pura coloca os polos onde se pediu, mas não zera o erro "
                                    f"de regime: a saída estaciona em ${fixo_latex(ganho, 4)}$ para um degrau unitário. "
                                    "Para seguir a referência é preciso o ganho de pré-alimentação ou o seguidor com "
                                    "integrador.")
    _tabela_de_metricas(doc, resposta["metricas"])
    _grafico_do_degrau(doc, resposta, "Resposta ao degrau com realimentação de estados", dominio)


def _bloco_do_observador(doc, projeto):
    erro, dominio = projeto["erroDoObservador"], projeto["dominio"]
    nome_a = dominio["simboloA"]
    if dominio["discreto"]:
        dinamica = (f"$\\|\\mathbf{{e}}(k)\\|$ sob $\\mathbf{{e}}(k+1) = ({nome_a} - \\mathbf{{L}}\\mathbf{{C}})"
                    "\\mathbf{e}(k)$:")
    else:
        dinamica = f"$\\|\\mathbf{{e}}(t)\\|$ sob $\\dot{{\\mathbf{{e}}}} = ({nome_a} - \\mathbf{{L}}\\mathbf{{C}})\\mathbf{{e}}$:"
    doc.paragrafo("Partindo de $\\mathbf{e}(0) = [1\\;1\\;\\ldots\\;1]^{\\mathsf{T}}$, a norma do erro de estimação "
                  + dinamica)
    grafico = G.GraficoTemporal(erro["duracao"], 0.0, float(erro["saidas"].max()), "Erro de estimação do observador",
                                (_eixo_do_tempo(dominio), "Norma do erro"))
    G.desenhar_resposta(grafico, erro, cor=G.CORES["observador"],
                        legenda="‖e(k)‖" if dominio["discreto"] else "‖e(t)‖")
    doc.figura(grafico.figura())


def _bloco_do_seguidor(doc, projeto):
    resposta = projeto["respostaDoSeguidor"]
    doc.paragrafo("Resposta ao degrau unitário na referência, com o integrador do erro em malha: "
                  "$\\dot{\\hat{\\mathbf{x}}} = (\\hat{\\mathbf{A}} + \\hat{\\mathbf{B}}\\hat{\\mathbf{K}})\\hat{\\mathbf{x}} "
                  "+ \\mathbf{B}_r r$.")
    _tabela_de_metricas(doc, resposta["metricas"])
    _grafico_do_degrau(doc, resposta, "Resposta do seguidor ao degrau unitário", projeto["dominio"])
    if resposta["metricas"] and abs(resposta["metricas"]["valorFinal"] - 1) < 1e-6:
        doc.aviso("sucesso", "A saída chega a $y(\\infty) = 1$: o erro de regime ao degrau é nulo.")


def _bloco_do_compensado(doc, projeto):
    compensado, dominio = projeto["compensado"], projeto["dominio"]
    nome_a, nome_b, variavel = dominio["simboloA"], dominio["simboloB"], dominio["variavel"]
    doc.paragrafo("Com o controlador alimentado pelo estado estimado, a dinâmica conjunta é "
                  f"$\\begin{{bmatrix}} {nome_a} & {nome_b}\\mathbf{{K}} \\\\ \\mathbf{{L}}\\mathbf{{C}} & "
                  f"{nome_a} + {nome_b}\\mathbf{{K}} - \\mathbf{{L}}\\mathbf{{C}} \\end{{bmatrix}}$, de ordem $2n$:")
    doc.formula(f"\\det({variavel}\\mathbf{{I}} - \\ldots) = {polinomio_latex(compensado['caracteristico'], variavel)}")
    doc.formula(tabela_latex(["\\text{Polo}", "\\text{Valor}"], [
        [f"{variavel}_{{{i}}}", complexo_latex(polo, 4)] for i, polo in enumerate(compensado["polos"], start=1)
    ]))
    doc.aviso("informacao", f"O conjunto reúne exatamente os polos de ${nome_a} + {nome_b}\\mathbf{{K}}$ e os de "
                            f"${nome_a} - \\mathbf{{L}}\\mathbf{{C}}$: é o princípio da separação, que permite projetar "
                            "os dois ganhos de forma independente.")


def passo_verificacao(doc, projeto):
    discreto = projeto["dominio"]["discreto"]
    blocos = []
    if projeto["compensado"] is not None:
        blocos.append(_bloco_do_compensado)
    if projeto["resposta"] is not None:
        blocos.append(_bloco_da_realimentacao)
    elif projeto["realimentacao"] and projeto["realimentacao"]["viavel"]:
        regiao = "fora do círculo unitário" if discreto else "fora do semiplano esquerdo"
        blocos.append(lambda alvo, _p: alvo.aviso(
            "atencao", f"A malha fechada tem polo {regiao}, então não há resposta ao degrau para medir."))
    if projeto["erroDoObservador"] is not None:
        blocos.append(_bloco_do_observador)
    if projeto["respostaDoSeguidor"] is not None:
        blocos.append(_bloco_do_seguidor)
    elif projeto["seguidor"] and projeto["seguidor"]["viavel"]:
        regiao = "fora do círculo unitário" if discreto else "fora do semiplano esquerdo"
        blocos.append(lambda alvo, _p: alvo.aviso(
            "atencao", f"O seguidor ficou com polo {regiao}, então não há resposta estável para medir."))

    if not blocos:
        doc.paragrafo("Sem projeto de ganhos, não há malha fechada para simular.")
    for indice, bloco in enumerate(blocos):
        if indice > 0:
            doc.separador()
        bloco(doc, projeto)


# Roteiro ------------------------------------------------------------------------

PASSOS = [
    {"rotulo": "O sistema em espaço de estados", "renderizar": passo_sistema},
    {"rotulo": "Discretização do sistema contínuo", "renderizar": passo_discretizacao,
     "aplicavel": lambda p: p["sistema"]["discretizacao"] is not None},
    {"rotulo": "Polinômio característico e estabilidade", "renderizar": passo_caracteristico},
    {"rotulo": "Matriz de controlabilidade", "renderizar": passo_controlabilidade},
    {"rotulo": "Matriz de observabilidade", "renderizar": passo_observabilidade},
    {"rotulo": "Realimentação de estados pela fórmula de Ackermann", "renderizar": passo_realimentacao,
     "aplicavel": lambda p: p["realimentacao"] is not None},
    {"rotulo": "Observador de estados pela fórmula de Ackermann", "renderizar": passo_observador,
     "aplicavel": lambda p: p["observador"] is not None},
    {"rotulo": "Seguidor de referência para o degrau", "renderizar": passo_seguidor,
     "aplicavel": lambda p: p["seguidor"] is not None},
    {"rotulo": "Verificação no tempo", "renderizar": passo_verificacao,
     "aplicavel": lambda p: any(p[chave] is not None
                                for chave in ("resposta", "erroDoObservador", "respostaDoSeguidor", "compensado"))},
]


def passos_de(projeto):
    """Numera só os passos que se aplicam, sem deixar buraco na contagem."""
    aplicaveis = [passo for passo in PASSOS if "aplicavel" not in passo or passo["aplicavel"](projeto)]
    return [{**passo, "titulo": f"**Passo {numero}:** {passo['rotulo']}"}
            for numero, passo in enumerate(aplicaveis, start=1)]


# Plano final --------------------------------------------------------------------

def _pontos_do_projeto(projeto):
    pontos = list(projeto["analise"]["estabilidade"]["polos"])
    for chave in ("realimentacao", "observador", "seguidor"):
        if projeto[chave] and projeto[chave]["viavel"]:
            pontos += projeto[chave]["polosObtidos"]
    return pontos


def montar_plano(projeto, compacto=False):
    discreto = projeto["dominio"]["discreto"]
    plano = G.Plano(_pontos_do_projeto(projeto), "" if compacto else
                    ("Polos no plano z" if discreto else "Polos no plano s"), compacto=compacto, discreto=discreto)
    G.desenhar_limite_de_estabilidade(plano, discreto)
    G.desenhar_polos_abertos(plano, projeto["analise"]["estabilidade"]["polos"], "Polos da planta (malha aberta)")
    if projeto["realimentacao"] and projeto["realimentacao"]["viavel"]:
        G.desenhar_polos_alocados(plano, projeto["realimentacao"]["polosObtidos"],
                                  "Polos de G + HK" if discreto else "Polos de A + BK")
    if projeto["seguidor"] and projeto["seguidor"]["viavel"]:
        G.desenhar_polos_alocados(plano, projeto["seguidor"]["polosObtidos"], "Polos do seguidor")
    if projeto["observador"] and projeto["observador"]["viavel"]:
        G.desenhar_polos_alocados(plano, projeto["observador"]["polosObtidos"],
                                  "Polos de G − LC" if discreto else "Polos de A − LC",
                                  cor=G.CORES["observador"], borda=G.CORES["observadorBorda"])
    return plano


def plano_final(doc, projeto, aberto=False):
    discreto = projeto["dominio"]["discreto"]
    corpo = doc.secao("Plano z: antes e depois do projeto" if discreto else "Plano s: antes e depois do projeto",
                      aberto)
    regiao = ("Tudo dentro do círculo tracejado é estável." if discreto
              else "Tudo à esquerda do eixo tracejado é estável.")
    corpo.paragrafo(f"Os polos da planta em malha aberta, junto com os que o projeto colocou. {regiao}")
    corpo.figura(montar_plano(projeto).figura())
