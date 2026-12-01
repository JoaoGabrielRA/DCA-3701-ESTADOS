"""Questões das listas: cada uma preenche o formulário com um clique."""

SISTEMA_1 = {"matrizA": "-4 3 0; -1 -4 -1; 0 0 -2", "matrizB": "0; 0; 3", "matrizC": "1 0 0"}
SISTEMA_2 = {"matrizA": "-5 1 0; 2 7 -1; 0 -3 6", "matrizB": "0; 0; 1", "matrizC": "1 -2 3"}

G_TERCEIRA_ORDEM = {"numerador": "3 4 -2", "denominador": "1 3 7 5"}
G_TERCEIRA_ORDEM_LATEX = "$G(s) = \\dfrac{3s^2 + 4s - 2}{s^3 + 3s^2 + 7s + 5}$"

ITENS_DA_ANALISE = [
    "**a.** Encontre o polinômio característico e determine se o sistema é estável;",
    "**b.** Calcule a matriz de controlabilidade e determine se o sistema é controlável;",
    "**c.** Calcule a matriz de observabilidade e determine se o sistema é observável.",
]

EXERCICIOS = [
    {
        "nome": "1º exercício",
        "questoes": [
            {
                "nome": "Questão 1, sistema 1",
                "enunciado": [
                    "Para o sistema 1, com $\\mathbf{A} = \\begin{bmatrix} -4 & 3 & 0 \\\\ -1 & -4 & -1 \\\\ 0 & 0 & -2 "
                    "\\end{bmatrix}$, $\\mathbf{B} = \\begin{bmatrix} 0 \\\\ 0 \\\\ 3 \\end{bmatrix}$ e "
                    "$\\mathbf{C} = \\begin{bmatrix} 1 & 0 & 0 \\end{bmatrix}$:",
                    *ITENS_DA_ANALISE,
                ],
                "fonte": "matrizes",
                **SISTEMA_1,
                "objetivo": "analise",
            },
            {
                "nome": "Questão 1, sistema 2",
                "enunciado": [
                    "Para o sistema 2, com $\\mathbf{A} = \\begin{bmatrix} -5 & 1 & 0 \\\\ 2 & 7 & -1 \\\\ 0 & -3 & 6 "
                    "\\end{bmatrix}$, $\\mathbf{B} = \\begin{bmatrix} 0 \\\\ 0 \\\\ 1 \\end{bmatrix}$ e "
                    "$\\mathbf{C} = \\begin{bmatrix} 1 & -2 & 3 \\end{bmatrix}$:",
                    *ITENS_DA_ANALISE,
                ],
                "fonte": "matrizes",
                **SISTEMA_2,
                "objetivo": "analise",
            },
            {
                "nome": "Questão 2",
                "enunciado": [
                    "Para o sistema 1:",
                    "**a.** Projete uma realimentação de estados $u(t) = \\mathbf{K}\\mathbf{x}(t)$ tal que os polos de "
                    "malha fechada sejam alocados em $s_{1,2} = -2 \\pm i$ e $s_3 = -10$;",
                    "**b.** Projete um observador de estados tal que seus polos sejam $s_{1,2} = -1 \\pm i$ e $s_3 = -10$.",
                ],
                "fonte": "matrizes",
                **SISTEMA_1,
                "objetivo": "completo",
                "polosK": "-2±1i, -10",
                "polosL": "-1±1i, -10",
            },
            {
                "nome": "Questão 3",
                "enunciado": [
                    "Para o sistema 2:",
                    "**c.** Projete uma realimentação de estados $u(t) = \\mathbf{K}\\mathbf{x}(t)$ tal que os polos de "
                    "malha fechada sejam alocados em $s_{1,2} = -2 \\pm i$ e $s_3 = -10$;",
                    "**d.** Projete um observador de estados tal que seus polos sejam $s_{1,2} = -1 \\pm i$ e $s_3 = -10$.",
                ],
                "fonte": "matrizes",
                **SISTEMA_2,
                "objetivo": "completo",
                "polosK": "-2±1i, -10",
                "polosL": "-1±1i, -10",
            },
            {
                "nome": "Questão 4, observador",
                "enunciado": [
                    f"Dado {G_TERCEIRA_ORDEM_LATEX}:",
                    "**a.** Encontre uma representação usando a forma canônica controlável;",
                    "**b.** Se for possível, projete um observador de estados com polos em $-1$, $-1$ e $-2$.",
                ],
                "fonte": "transferencia",
                **G_TERCEIRA_ORDEM,
                "forma": "controlavel",
                "objetivo": "observador",
                "polosL": "-1, -1, -2",
            },
            {
                "nome": "Questão 4, realimentação",
                "enunciado": [
                    f"Dado {G_TERCEIRA_ORDEM_LATEX}:",
                    "**c.** Se for possível, projete uma realimentação de estados $u(t) = \\mathbf{K}\\mathbf{x}(t)$ tal "
                    "que os polos de malha fechada sejam alocados em $-4$, $-4$ e $-5$.",
                ],
                "fonte": "transferencia",
                **G_TERCEIRA_ORDEM,
                "forma": "controlavel",
                "objetivo": "realimentacao",
                "polosK": "-4, -4, -5",
            },
        ],
    },
    {
        "nome": "2º exercício",
        "questoes": [
            {
                "nome": "Questão 1",
                "enunciado": [
                    f"Dado {G_TERCEIRA_ORDEM_LATEX}:",
                    "**a.** Encontre uma representação usando a forma canônica controlável;",
                    "**b.** Se for possível, projete um seguidor de referência para entradas do tipo degrau, tal que os "
                    "polos do seguidor sejam $-1{,}0 \\pm 0{,}1i$, $-5$ e $-12$.",
                ],
                "fonte": "transferencia",
                **G_TERCEIRA_ORDEM,
                "forma": "controlavel",
                "objetivo": "seguidor",
                "polosSeguidor": "-1±0.1i, -5, -12",
            },
            {
                "nome": "Questão 2",
                "enunciado": [
                    "Dado o sistema com $\\mathbf{A} = \\begin{bmatrix} -6 & 1 & 0 \\\\ -11 & 0 & 1 \\\\ -6 & 0 & 0 "
                    "\\end{bmatrix}$, $\\mathbf{B} = \\begin{bmatrix} 2 \\\\ 6 \\\\ 2 \\end{bmatrix}$ e "
                    "$\\mathbf{C} = \\begin{bmatrix} 1 & 0 & 0 \\end{bmatrix}$, projete um controlador seguidor de "
                    "referências do tipo degrau, tal que os polos de malha fechada do seguidor sejam "
                    "$-1{,}0 \\pm 0{,}1i$, $-5$ e $-12$.",
                ],
                "fonte": "matrizes",
                "matrizA": "-6 1 0; -11 0 1; -6 0 0",
                "matrizB": "2; 6; 2",
                "matrizC": "1 0 0",
                "objetivo": "seguidor",
                "polosSeguidor": "-1±0.1i, -5, -12",
            },
            {
                "nome": "Questão 3",
                "enunciado": [
                    "Dado $G(s) = \\dfrac{2s + 1}{s(s + 3)}$:",
                    "**a.** Obtenha uma representação deste sistema na forma canônica controlável;",
                    "**b.** Projete um seguidor de referência para entradas do tipo degrau, tal que todos os polos de "
                    "malha fechada se localizem em $-1$.",
                ],
                "fonte": "transferencia",
                "numerador": "2 1",
                "denominador": "s(s+3)",
                "forma": "controlavel",
                "objetivo": "seguidor",
                "polosSeguidor": "-1, -1, -1",
            },
            {
                "nome": "Questão 4",
                "enunciado": [
                    "Um dado sistema tem a função de transferência $G(s) = \\dfrac{3}{s^2 + 2s - 4}$:",
                    "**a.** Obtenha uma representação deste sistema na forma canônica observável;",
                    "**b.** Projete um controlador seguidor de referência, tal que os polos de malha fechada sejam "
                    "$-2$, $-2$ e $-3$.",
                ],
                "fonte": "transferencia",
                "numerador": "3",
                "denominador": "1 2 -4",
                "forma": "observavel",
                "objetivo": "seguidor",
                "polosSeguidor": "-2, -2, -3",
            },
        ],
    },
    {
        "nome": "3º exercício",
        "questoes": [
            {
                "nome": "Questão 1",
                "enunciado": [
                    "Dado o sistema discreto $\\mathbf{x}_{k+1} = \\begin{bmatrix} 1{,}0 & 0{,}1 \\\\ 0{,}5 & 0{,}1 "
                    "\\end{bmatrix}\\mathbf{x}_k + \\begin{bmatrix} 1{,}0 \\\\ 0{,}1 \\end{bmatrix}\\mathbf{u}_k$, "
                    "$\\mathbf{y}_k = \\begin{bmatrix} 1 & 1 \\end{bmatrix}\\mathbf{x}_k$:",
                    "**a.** Determine os polos do sistema e diga se ele é estável, ou não;",
                    "**b.** Determine a matriz de controlabilidade do sistema e diga se ele é controlável, ou não;",
                    "**c.** Determine a matriz de observabilidade do sistema e diga se ele é observável, ou não.",
                ],
                "dominio": "discreto",
                "fonte": "matrizes",
                "matrizA": "1.0 0.1; 0.5 0.1",
                "matrizB": "1.0; 0.1",
                "matrizC": "1 1",
                "objetivo": "analise",
            },
            {
                "nome": "Questão 2",
                "enunciado": [
                    "Dado o sistema discreto $\\mathbf{x}_{k+1} = \\begin{bmatrix} 0{,}0877 & 0{,}1786 & -0{,}0691 "
                    "\\\\ -0{,}0595 & 0{,}0877 & -0{,}1056 \\\\ 0{,}0000 & 0{,}0000 & 0{,}3679 \\end{bmatrix}"
                    "\\mathbf{x}_k + \\begin{bmatrix} -0{,}0561 \\\\ -0{,}1438 \\\\ 0{,}9482 \\end{bmatrix}u_k$, "
                    "$y_k = \\begin{bmatrix} 1 & 0 & 0 \\end{bmatrix}\\mathbf{x}_k$:",
                    "**a.** Projete uma realimentação de estados $u_k = \\mathbf{K}\\mathbf{x}_k$ tal que os polos de "
                    "malha fechada sejam alocados em $z_{1,2} = -0{,}5 \\pm 0{,}5i$ e $z_3 = 0{,}5$;",
                    "**b.** Projete um observador de estados tal que seus polos sejam $z_{1,2} = 0{,}9 \\pm 0{,}1i$ e "
                    "$z_3 = 0{,}1$.",
                ],
                "dominio": "discreto",
                "fonte": "matrizes",
                "matrizA": "0.0877 0.1786 -0.0691; -0.0595 0.0877 -0.1056; 0.0000 0.0000 0.3679",
                "matrizB": "-0.0561; -0.1438; 0.9482",
                "matrizC": "1 0 0",
                "objetivo": "completo",
                "polosK": "-0.5±0.5i, 0.5",
                "polosL": "0.9±0.1i, 0.1",
            },
            {
                "nome": "Questão 3",
                "enunciado": [
                    "Dado o sistema contínuo $\\dot{\\mathbf{x}} = \\begin{bmatrix} 0 & 1 \\\\ 0 & 0 \\end{bmatrix}"
                    "\\mathbf{x} + \\begin{bmatrix} 0 \\\\ 1 \\end{bmatrix}u$, "
                    "$y = \\begin{bmatrix} 1 & 1 \\end{bmatrix}\\mathbf{x}$:",
                    "**a.** Obtenha uma representação discreta $\\mathbf{x}(k+1) = \\mathbf{G}\\mathbf{x}(k) + "
                    "\\mathbf{H}u(k)$, para $T = 1$ s;",
                    "**b.** Se for possível, projete uma realimentação de estados $u(k) = \\mathbf{K}\\mathbf{x}(k)$ "
                    "tal que os polos de malha fechada sejam alocados em $z_{1,2} = 0{,}25 \\pm 0{,}5i$;",
                    "**c.** Se for possível utilizar estados estimados para fazer a realimentação, projete um "
                    "observador de estados tal que os polos do observador sejam $z_1 = -0{,}5$ e $z_2 = 0{,}5$.",
                ],
                "dominio": "discretizar",
                "periodo": "1",
                "fonte": "matrizes",
                "matrizA": "0 1; 0 0",
                "matrizB": "0; 1",
                "matrizC": "1 1",
                "objetivo": "completo",
                "polosK": "0.25±0.5i",
                "polosL": "-0.5, 0.5",
            },
        ],
    },
    {
        "nome": "4º exercício",
        "questoes": [
            {
                "nome": "Questão 1",
                "enunciado": [
                    "Dado $G(s) = \\dfrac{3s - 2}{s^2 + s}$:",
                    "**a.** Encontre uma representação usando a forma canônica controlável;",
                    "**b.** Obtenha uma representação (matrizes $\\mathbf{G}$ e $\\mathbf{H}$) no domínio discreto "
                    "para esse sistema, considerando um período de amostragem de 1 s;",
                    "**c.** Projete um seguidor de referência, para entradas do tipo degrau, tal que os polos do "
                    "seguidor sejam $0{,}5 \\pm 0{,}2i$ e $-0{,}1$.",
                ],
                "dominio": "discretizar",
                "periodo": "1",
                "fonte": "transferencia",
                "numerador": "3 -2",
                "denominador": "s(s+1)",
                "forma": "controlavel",
                "objetivo": "seguidor",
                "polosSeguidor": "0.5±0.2i, -0.1",
            },
            {
                "nome": "Questão 2",
                "enunciado": [
                    "Dado o sistema discreto $\\mathbf{x}_{k+1} = \\begin{bmatrix} 1 & 0 & 2 \\\\ 0 & 1 & 0 \\\\ "
                    "2 & 3 & -1 \\end{bmatrix}\\mathbf{x}_k + \\begin{bmatrix} -1 \\\\ 2 \\\\ 0 \\end{bmatrix}"
                    "\\mathbf{u}_k$, $\\mathbf{y}_k = \\begin{bmatrix} 1 & 0 & 1 \\end{bmatrix}\\mathbf{x}_k$, se for "
                    "possível, projete um seguidor de referência, para entradas do tipo degrau, tal que os polos do "
                    "seguidor sejam $\\pm 0{,}5 \\pm 0{,}5i$.",
                ],
                "dominio": "discreto",
                "fonte": "matrizes",
                "matrizA": "1 0 2; 0 1 0; 2 3 -1",
                "matrizB": "-1; 2; 0",
                "matrizC": "1 0 1",
                "objetivo": "seguidor",
                "polosSeguidor": "0.5±0.5i, -0.5±0.5i",
            },
        ],
    },
]
