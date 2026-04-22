import os
import argparse
import random
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.lines import Line2D
import numpy as np

TAMANHO = 50
RVISAO = 1
NUM_FORMIGAS = 50
ITERACOES = 1000000
PASSO = 1000

CORES = {
    1: "#35115C",
    2: "#2406E8",
    3: "#033E0F",
    4: "#863385",
    5: "#E16805",
    6: "#B73333",
    7: "#CFA116",
    8: "#9DDE13",
    9: "#04B713",
    10: "#9E177E",
    11: "#056D51",
    12: "#03478B",
    13: "#9140B9",
    14: "#1B011F",
    15: "#EAA2CC"
}

K2 = 0.3
K1 = 0.1

matriz = [[None for _ in range(TAMANHO)] for _ in range(TAMANHO)]


class Item:
    def __init__(self, grupo, x, y):
        self.grupo = grupo
        self.x = x
        self.y = y

    def __repr__(self):
        return f"I{self.grupo}"


class Formiga:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.carregando = False
        self.item = None


def carregar_txt(nome):
    dados = []
    with open(nome) as f:
        for linha in f:
            if linha.startswith("#") or linha.strip() == "":
                continue
            x, y, g = linha.split()
            x = float(x.replace(",", "."))
            y = float(y.replace(",", "."))
            g = int(g)
            dados.append((x, y, g))
    return dados


def dist(a, b):
    return np.sqrt((a.x - b.x)**2 + (a.y - b.y)**2)


def similaridade(x, y):
    item = matriz[x][y]
    if item is None:
        return 0

    soma = 0
    cont = 0

    for i in range(x - RVISAO, x + RVISAO + 1):
        for j in range(y - RVISAO, y + RVISAO + 1):
            if i < 0 or j < 0 or i >= TAMANHO or j >= TAMANHO:
                continue
            if i == x and j == y:
                continue
            viz = matriz[i][j]
            if viz is None:
                continue
            d = dist(item, viz)
            if d > 0:
                soma += 1 / d
            cont += 1

    if cont == 0:
        return 0
    return soma / cont


def pegar(formiga):
    if formiga.carregando:
        return
    f = similaridade(formiga.x, formiga.y)
    p = (K1 / (K1 + f)) ** 2
    if p > random.random():
        formiga.carregando = True
        formiga.item = matriz[formiga.x][formiga.y]
        matriz[formiga.x][formiga.y] = None


def largar(formiga):
    # Coloca o item temporariamente para calcular similaridade com vizinhos
    matriz[formiga.x][formiga.y] = formiga.item
    f = similaridade(formiga.x, formiga.y)

    p = (f / (K2 + f)) ** 2
    if p > random.random():
        formiga.item = None
        formiga.carregando = False
    else:
        # Desfaz colocação temporária
        matriz[formiga.x][formiga.y] = None


def mover(formiga):
    d = random.randint(0, 3)
    if d == 0:
        formiga.x = (formiga.x - 1) % TAMANHO
    elif d == 1:
        formiga.x = (formiga.x + 1) % TAMANHO
    elif d == 2:
        formiga.y = (formiga.y - 1) % TAMANHO
    else:
        formiga.y = (formiga.y + 1) % TAMANHO


def criar_ambiente(arquivo):
    dados = carregar_txt(arquivo)
    for x, y, g in dados:
        while True:
            i = random.randint(0, TAMANHO - 1)
            j = random.randint(0, TAMANHO - 1)
            if matriz[i][j] is None:
                matriz[i][j] = Item(g, x, y)
                break


def extrair_pontos(m):
    xs, ys, cs = [], [], []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            item = m[i][j]
            if item is not None:
                xs.append(j + 0.5)
                ys.append(i + 0.5)
                cs.append(CORES[item.grupo])
    return xs, ys, cs


def extrair_formigas(formigas):
    fx, fy = [], []
    cx, cy = [], []
    for f in formigas:
        if f.carregando:
            cx.append(f.y)
            cy.append(f.x)
        else:
            fx.append(f.y)
            fy.append(f.x)
    return fx, fy, cx, cy


def grupos_presentes():
    grupos = set()
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if matriz[i][j] is not None:
                grupos.add(matriz[i][j].grupo)
    return sorted(grupos)


def salvar_matriz(m, nome, grupos=None):
    xs, ys, cs = extrair_pontos(m)

    fig, ax = plt.subplots(figsize=(8, 6))

    tam_item = (300 / TAMANHO) ** 2

    if xs:
        ax.scatter(xs, ys, c=cs, marker="*", s=tam_item, linewidths=0)

    ax.set_xlim(0, TAMANHO)
    ax.set_ylim(0, TAMANHO)
    ax.set_aspect("equal")

    passo = max(1, TAMANHO // 10)
    ax.set_xticks(range(0, TAMANHO + 1, passo))
    ax.set_yticks(range(0, TAMANHO + 1, passo))
    ax.set_title(nome.replace(".png", ""))

    if grupos:
        legend_items = [
            Line2D([0], [0], marker='*', color='w', markerfacecolor=CORES[g],
                   markeredgecolor='none', markersize=10, label=f'Grupo {g}')
            for g in grupos
        ]
        ax.legend(handles=legend_items, loc="upper left",
                  bbox_to_anchor=(1.02, 1), borderaxespad=0, fontsize=9)

    fig.savefig(os.path.join("hetero", nome), bbox_inches="tight")
    plt.close(fig)


def simular(grupos, formigas):
    salvos = {int(ITERACOES * p) for p in (0.2, 0.4, 0.6, 0.8)}

    for it in range(1, ITERACOES + 1):
        for f in formigas:
            mover(f)
            if not f.carregando and matriz[f.x][f.y] is not None:
                pegar(f)
            elif f.carregando and matriz[f.x][f.y] is None:
                largar(f)

        if it in salvos:
            salvar_matriz(matriz, f"matriz_{it}.png", grupos)

        if it % 50000 == 0:
            print(f"  {it}/{ITERACOES} iterações")

    salvar_matriz(matriz, "matriz_final.png", grupos)


def animar(grupos, formigas):
    fig, ax = plt.subplots(figsize=(8, 6))

    tam_item = (300 / TAMANHO) ** 2
    tam_formiga = (120 / TAMANHO) ** 2

    itens_plot = ax.scatter([], [], marker="*", s=tam_item, linewidths=0)
    formigas_plot = ax.scatter([], [], c="black", s=tam_formiga, zorder=5)
    carregando_plot = ax.scatter([], [], c="red", s=tam_formiga, zorder=5)

    titulo = ax.set_title("Iteração 0")

    ax.set_xlim(0, TAMANHO)
    ax.set_ylim(0, TAMANHO)
    ax.set_aspect("equal")

    passo = max(1, TAMANHO // 10)
    ax.set_xticks(range(0, TAMANHO + 1, passo))
    ax.set_yticks(range(0, TAMANHO + 1, passo))

    legend_items = []
    for grupo in grupos:
        legend_items.append(
            Line2D([0], [0], marker='*', color='w',
                   markerfacecolor=CORES[grupo], markeredgecolor='none',
                   markersize=10, label=f'Grupo {grupo}')
        )
    legend_items.append(
        Line2D([0], [0], marker='o', color='w', markerfacecolor='black',
               markersize=7, label='Formiga')
    )
    legend_items.append(
        Line2D([0], [0], marker='o', color='w', markerfacecolor='red',
               markersize=7, label='Formiga (carregando)')
    )

    ax.legend(handles=legend_items, loc="upper left",
              bbox_to_anchor=(1.02, 1), borderaxespad=0, fontsize=9)
    fig.subplots_adjust(left=0.08, right=0.72, top=0.93, bottom=0.08)

    salvos = {int(ITERACOES * p) for p in (0.2, 0.4, 0.6, 0.8)}

    def update(frame):
        inicio = frame * PASSO
        fim = min(inicio + PASSO, ITERACOES)

        for _ in range(inicio, fim):
            for f in formigas:
                mover(f)
                if not f.carregando and matriz[f.x][f.y] is not None:
                    pegar(f)
                elif f.carregando and matriz[f.x][f.y] is None:
                    largar(f)

        titulo.set_text(f"Iteração {fim}")

        if fim in salvos:
            salvar_matriz(matriz, f"matriz_{fim}.png", grupos)
        if fim >= ITERACOES:
            salvar_matriz(matriz, "matriz_final.png", grupos)

        xs, ys, cs = extrair_pontos(matriz)
        if xs:
            itens_plot.set_offsets(np.c_[xs, ys])
            itens_plot.set_facecolor(cs)
        else:
            itens_plot.set_offsets(np.empty((0, 2)))

        fx, fy, cx, cy = extrair_formigas(formigas)
        formigas_plot.set_offsets(np.c_[fx, fy] if fx else np.empty((0, 2)))
        carregando_plot.set_offsets(np.c_[cx, cy] if cx else np.empty((0, 2)))

        return itens_plot, formigas_plot, carregando_plot

    frames = int(ITERACOES // PASSO + 1)

    ani = animation.FuncAnimation(
        fig, update, frames=frames, interval=500, repeat=False
    )

    #plt.show()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--animacao", action="store_true", help="Exibir animação em tempo real")
    args = parser.parse_args()

    os.makedirs("hetero", exist_ok=True)

    criar_ambiente("grupo4.txt")

    grupos = grupos_presentes()

    salvar_matriz(matriz, "matriz_inicial.png", grupos)

    formigas = []
    for _ in range(NUM_FORMIGAS):
        x = random.randint(0, TAMANHO - 1)
        y = random.randint(0, TAMANHO - 1)
        formigas.append(Formiga(x, y))

    if args.animacao:
        animar(grupos, formigas)
    else:
        print("Rodando simulação sem animação...")
        simular(grupos, formigas)
        print("Concluído. Imagens salvas em hetero/")


if __name__ == "__main__":
    main()
