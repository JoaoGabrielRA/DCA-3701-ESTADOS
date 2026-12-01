<div align="center" markdown="1">

# Espaço de estados: alocação de polos, observador e seguidor

**Controlabilidade, observabilidade e projeto por Ackermann, com a conta inteira, passo a passo — em Python e Streamlit.**

![Licença de código: MIT](https://img.shields.io/badge/c%C3%B3digo-MIT-blue) ![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab) ![Streamlit](https://img.shields.io/badge/Streamlit-app-ff4b4b)

**João Gabriel R. de Azevedo**<br>
DCA-3701 Projeto de Sistemas de Controle · 3ª unidade · DCA · UFRN

</div>

---

Informe o sistema por $\mathbf{A}$, $\mathbf{B}$ e $\mathbf{C}$ ou por $G(s)$, em tempo contínuo ou
discreto. O app monta a forma canônica, acha o polinômio característico por Faddeev-LeVerrier, monta
as matrizes $\mathbf{U}$ e $\mathbf{V}$ para decidir controlabilidade e observabilidade, e projeta por
Ackermann a realimentação de estados, o observador e o seguidor de referência para o degrau, conferindo
tudo na resposta simulada. No tempo discreto o critério de estabilidade passa a ser o círculo unitário,
e um sistema contínuo pode ser discretizado por segurador de ordem zero com período $T$.

**[Os passos](#os-passos)** · **[Rodar local](#rodar-local)** · **[Publicar no Streamlit](#publicar-no-streamlit-community-cloud)** · **[Estrutura](#estrutura)** · **[Testes](#testes)**

## Destaques

|||
|---|---|
| **Duas entradas** | matrizes $\mathbf{A}$, $\mathbf{B}$, $\mathbf{C}$ ou $G(s)$, que vira forma canônica |
| **Contínuo e discreto** | o mesmo roteiro em $s$ ou em $z$: no discreto as matrizes são $\mathbf{G}$ e $\mathbf{H}$, e a estabilidade vale por $\lvert z \rvert < 1$ |
| **Discretização por SOZ** | $\mathbf{G}(T) = e^{\mathbf{A}T}$ e $\mathbf{H}(T) = \left(\int_0^T e^{\mathbf{A}t}dt\right)\mathbf{B}$, pela matriz aumentada, sem precisar inverter $\mathbf{A}$ |
| **Formas canônicas** | controlável e observável, montadas dos $\alpha_i$ e $\beta_i$ da folha de fórmulas |
| **Estabilidade** | $\det(s\mathbf{I} - \mathbf{A})$ por Faddeev-LeVerrier, com as raízes classificadas |
| **Controlabilidade** | $\mathbf{U} = [\mathbf{B}\;\mathbf{AB}\;\dots\;\mathbf{A}^{n-1}\mathbf{B}]$, com $\det$, posto e a inversa |
| **Observabilidade** | $\mathbf{V} = [\mathbf{C};\mathbf{CA};\dots;\mathbf{CA}^{n-1}]$, com $\det$, posto e a inversa |
| **Realimentação de estados** | $\mathbf{K} = -[0\;\dots\;1]\mathbf{U}^{-1}q_c(\mathbf{A})$, na convenção $u = \mathbf{K}\mathbf{x}$ da disciplina |
| **Observador** | $\mathbf{L} = q_o(\mathbf{A})\mathbf{V}^{-1}[0\;\dots\;1]^{\mathsf{T}}$ e a dinâmica do erro |
| **Princípio da separação** | a dinâmica conjunta de ordem $2n$ e seus polos, quando há $\mathbf{K}$ e $\mathbf{L}$ |
| **Seguidor de referência** | integrador do erro, par aumentado de ordem $n+1$, $\mathbf{K}$ e $k_I$, erro de regime nulo |
| **Entrada flexível** | $G(s)$ aceita `s(s+3)`, `(s+2)^2` ou a lista de coeficientes; os polos aceitam `-1±0,1i, -5, -12` |
| **A conta, não só o resultado** | fórmula, substituição e resultado de cada passo, em LaTeX |
| **Projeto conferido** | polinômio característico obtido, polos alocados e resposta ao degrau simulada |
| **Questões da lista** | cada questão dos quatro exercícios preenche o formulário com um clique |
| **PDF** | **Baixar PDF** gera o relatório do projeto aberto; **PDF da lista** resolve a lista inteira |
| **Link que reabre o projeto** | os campos vão para a barra de endereços |

## Os passos

| | Passo | O que aparece |
|---|---|---|
| 1 | Sistema em espaço de estados | $\mathbf{A}$, $\mathbf{B}$, $\mathbf{C}$, a forma canônica quando a entrada é $G(s)$, e a volta a $G(s)$ |
| 1b | Discretização | a matriz aumentada, sua exponencial e o par $\mathbf{G}$, $\mathbf{H}$ (só quando se pede discretizar) |
| 2 | Polinômio característico | os traços de Faddeev-LeVerrier, $\det(s\mathbf{I} - \mathbf{A})$, as raízes e o veredito de estabilidade |
| 3 | Controlabilidade | cada coluna $\mathbf{A}^k\mathbf{B}$, a matriz $\mathbf{U}$, $\det \mathbf{U}$, o posto e $\mathbf{U}^{-1}$ |
| 4 | Observabilidade | cada linha $\mathbf{C}\mathbf{A}^k$, a matriz $\mathbf{V}$, $\det \mathbf{V}$, o posto e $\mathbf{V}^{-1}$ |
| 5 | Realimentação de estados | $q_c(s)$, $q_c(\mathbf{A})$ termo a termo, $\mathbf{K}$, $\mathbf{A} + \mathbf{B}\mathbf{K}$ e os polos obtidos |
| 6 | Observador | $q_o(s)$, $q_o(\mathbf{A})$, $\mathbf{L}$, $\mathbf{A} - \mathbf{L}\mathbf{C}$ e os polos do erro |
| 7 | Seguidor de referência | o par aumentado, $\hat{\mathbf{U}}$, $\hat{\mathbf{K}} = [\mathbf{K}\;\;k_I]$ e o ganho estático |
| 8 | Verificação no tempo | polos da dinâmica conjunta, resposta ao degrau e queda do erro de estimação |

Os passos são numerados conforme aparecem, sem buraco: um objetivo que dispensa o observador não deixa
um número faltando, e a discretização entra no meio sem empurrar a conta.

No tempo discreto todo esse roteiro troca $s$ por $z$, $\mathbf{A}$ por $\mathbf{G}$ e $\mathbf{B}$ por
$\mathbf{H}$. A matriz de controlabilidade vira $[\mathbf{H}\;\mathbf{G}\mathbf{H}\;\dots]$, a resposta
ao degrau vira a recursão $\mathbf{x}(k+1) = \mathbf{G}\mathbf{x}(k) + \mathbf{H}u(k)$ desenhada em
escada, e o ganho estático passa a ser $\mathbf{C}(\mathbf{I} - \mathbf{G})^{-1}\mathbf{H}$.

Depois dos passos vem o plano $s$, ou o plano $z$ com o círculo unitário, com os polos da planta e os
que o projeto colocou. Quando o sistema não é controlável ou não é observável, o passo correspondente
explica por que a fórmula de Ackermann não se aplica, em vez de devolver um número sem sentido.

A convenção de sinal segue a folha de fórmulas da disciplina: $u(t) = \mathbf{K}\mathbf{x}(t)$, com
$\mathbf{K} = -[0\;\dots\;1]\mathbf{U}^{-1}q_c(\mathbf{A})$ e malha fechada $\mathbf{A} + \mathbf{B}\mathbf{K}$.
O passo 5 mostra também o ganho na convenção $u = -\mathbf{K}\mathbf{x}$, usada por boa parte da
bibliografia.

## Rodar local

```bash
pip install -r requirements.txt
streamlit run app.py
```

Depois abra <http://localhost:8501>.

**Como usar:** escolha o domínio e informe por matrizes ou por $G(s)$. Nas matrizes, `;` separa as
linhas e o espaço separa os elementos, como em `-4 3 0; -1 -4 -1; 0 0 -2`. Em $G(s)$, vale a expressão,
como `s(s+3)`, ou os coeficientes em ordem decrescente de $s$. Escolha o objetivo, informe os polos
desejados com vírgula entre eles e `±` para o par conjugado, por exemplo `-1±0,1i, -5, -12`, e clique
em **Resolver**. O seguidor pede $n+1$ polos, porque o integrador do erro acrescenta um estado.

No domínio **Tempo discreto**, as matrizes informadas já são $\mathbf{G}$ e $\mathbf{H}$, e os polos
desejados são valores de $z$, como `-0.5±0.5i, 0.5`. Em **Contínuo, discretizar com T**, entram
$\mathbf{A}$ e $\mathbf{B}$ mais o período $T$: o app discretiza e projeta sobre o modelo discreto.

**PDF:** **Baixar PDF**, acima do resultado, e **PDF da lista**, ao lado das questões, baixam um
relatório HTML com todos os passos abertos e os gráficos em vetor. Abra o arquivo no navegador e use
**Imprimir → Salvar como PDF** (há um botão para isso no topo do relatório).

## Publicar no Streamlit Community Cloud

1. Suba esta pasta para um repositório no GitHub (com `app.py` e `requirements.txt` na raiz).
2. Em <https://share.streamlit.io>, clique em **Create app** → **Deploy a public app from GitHub**.
3. Escolha o repositório, o branch `main` e o arquivo principal `app.py`. Em **Advanced settings**,
   selecione Python 3.11 ou mais novo.
4. Clique em **Deploy**. O tema claro vem de `.streamlit/config.toml`.

## Estrutura

```
app.py                  página Streamlit: formulário, questões da lista e resultado
assets/                 marcas da UFRN e do DCA
espaco_estados/
├── autoria.py          nome do autor e da disciplina (um lugar só)
├── nucleo/             polinômios, raízes, matrizes, leitura de entrada e de polos
├── espaco/             domínio, sistema, discretização, análise, Ackermann, seguidor e simulação
├── formatacao/         números, matrizes e conversão para LaTeX
└── interface/          documento em blocos, os passos, gráficos (matplotlib), questões da lista,
                        renderização no Streamlit e no relatório HTML
testes/                 suíte em pytest
```

A direção de dependência é fixa: `nucleo` não conhece ninguém, `espaco` usa `nucleo`, `formatacao`
só traduz resultados, e `interface` é a única camada que conhece Streamlit e matplotlib. Os passos
escrevem num `Documento` em blocos, que é desenhado tanto na tela quanto no relatório para PDF. Um
objetivo novo entra como mais uma entrada em `espaco/projeto.py` e um passo em `interface/passos.py`,
e as questões de outra lista entram em `interface/exercicios.py`.

## Testes

```bash
pip install pytest
python -m pytest testes
```

`test_projeto.py` resolve as questões dos quatro exercícios e confere os ganhos, os polos alocados e o
ganho estático do seguidor; no 3º exercício confere ainda o veredito pelo círculo unitário, a
discretização contra a fórmula fechada e a recursão discreta. Cobre também os casos recusados, como
planta não controlável, planta não observável e número errado de polos. `test_matrizes.py` cobre
inversa, posto, determinante, o polinômio característico (inclusive contra Cayley-Hamilton) e a
leitura de matrizes e de listas de polos. `test_interface.py` monta o documento de cada questão e o
relatório de cada lista, caçando exceção, `None` e `NaN` no texto.

## Licença

Código sob licença MIT, em [LICENSE](LICENSE). As marcas da UFRN e do DCA em `assets/`
pertencem às respectivas instituições e aparecem apenas para identificar a disciplina.
