import os
import argparse
import random
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.lines import Line2D
import numpy as np

TAMANHO = 50
NUM_ITENS = 600
RVISAO = 1
NUM_FORMIGAS = 50
ITERACOES = 500000
PASSO = 1000

K2 = 0.3
K1 = 0.1

COR_ITEM = (0.314, 0.188, 0.314)
matriz = [[None for _ in range(TAMANHO)] for _ in range(TAMANHO)]


class Formiga:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.carregando = False
        self.item = None


def densidade(x, y):
    itens = 0
    for i in range(x - RVISAO, x + RVISAO + 1):
        for j in range(y - RVISAO, y + RVISAO + 1):
            if i < 0 or j < 0 or i >= TAMANHO or j >= TAMANHO:
                continue
            if i == x and j == y:
                continue
            if matriz[i][j] is not None:
                itens += 1
    quant = (2 * RVISAO + 1) ** 2 - 1
    return itens / quant


def pegar(formiga):
    f = densidade(formiga.x, formiga.y)
    p = (K1 / (K1 + f)) ** 2
    if p > random.random():
        formiga.carregando = True
        formiga.item = matriz[formiga.x][formiga.y]
        matriz[formiga.x][formiga.y] = None


def largar(formiga):
    f = densidade(formiga.x, formiga.y)
    p = (f / (K2 + f)) ** 2
    if p > random.random():
        matriz[formiga.x][formiga.y] = formiga.item
        formiga.item = None
        formiga.carregando = False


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


def criar_ambiente(tamanho, num_itens):
    for _ in range(num_itens):
        while True:
            x = random.randint(0, tamanho - 1)
            y = random.randint(0, tamanho - 1)
            if matriz[x][y] is None:
                matriz[x][y] = 1
                break
    return matriz


def extrair_pontos(m):
    xs, ys = [], []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if m[i][j] is not None:
                xs.append(j + 0.5)
                ys.append(i + 0.5)
    return xs, ys


def extrair_formigas(formigas):
    fx, fy = [], []
    cx, cy = [], []
    for f in formigas:
        if f.carregando:
            cx.append(f.y + 0.5)
            cy.append(f.x + 0.5)
        else:
            fx.append(f.y + 0.5)
            fy.append(f.x + 0.5)
    return fx, fy, cx, cy


def salvar_matriz(m, nome):
    caminho = os.path.join("homo", nome)

    xs, ys = extrair_pontos(m)

    fig, ax = plt.subplots(figsize=(8, 6))

    tam_item = (300 / TAMANHO) ** 2

    if xs:
        ax.scatter(xs, ys, marker="*", s=tam_item, color=COR_ITEM, linewidths=0)

    ax.set_xlim(0, TAMANHO)
    ax.set_ylim(0, TAMANHO)
    ax.set_aspect("equal")

    passo = max(1, TAMANHO // 10)
    ax.set_xticks(range(0, TAMANHO + 1, passo))
    ax.set_yticks(range(0, TAMANHO + 1, passo))
    ax.set_title(nome.replace(".jpg", "").replace("_", " "))

    legend_items = [
        Line2D([0], [0], marker='*', color='w', markerfacecolor=COR_ITEM,
               markersize=10, label='Item'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='black',
               markersize=7, label='Formiga'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='red',
               markersize=7, label='Formiga (carregando)'),
    ]
    ax.legend(handles=legend_items, loc="upper left",
              bbox_to_anchor=(1.02, 1), borderaxespad=0, fontsize=9)

    fig.savefig(caminho, bbox_inches="tight")
    plt.close(fig)


def simular(formigas):
    salvos = {int(ITERACOES * p) for p in (0.2, 0.4, 0.6, 0.8)}

    for it in range(1, ITERACOES + 1):
        for f in formigas:
            mover(f)
            if not f.carregando and matriz[f.x][f.y] is not None:
                pegar(f)
            elif f.carregando and matriz[f.x][f.y] is None:
                largar(f)

        if it in salvos:
            salvar_matriz(matriz, f"iteracao_{it}.jpg")

        if it % 50000 == 0:
            print(f"  {it}/{ITERACOES} iterações")

    salvar_matriz(matriz, "final.jpg")


def animar(formigas):
    fig, ax = plt.subplots(figsize=(7, 5))

    tam_item = (300 / TAMANHO) ** 2
    tam_formiga = (120 / TAMANHO) ** 2
    passo = max(1, TAMANHO // 10)

    itens_plot = ax.scatter([], [], marker="*", s=tam_item, color=COR_ITEM, linewidths=0)
    formigas_plot = ax.scatter([], [], c="black", s=tam_formiga, zorder=5)
    carregando_plot = ax.scatter([], [], c="red", s=tam_formiga, zorder=5)
    titulo = ax.set_title("Iteração 0")

    ax.set_xlim(0, TAMANHO)
    ax.set_ylim(0, TAMANHO)
    ax.set_aspect("equal")
    ax.set_xticks(range(0, TAMANHO + 1, passo))
    ax.set_yticks(range(0, TAMANHO + 1, passo))

    legend_items = [
        Line2D([0], [0], marker='*', color='w', markerfacecolor=COR_ITEM,
               markersize=10, label='Item'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='black',
               markersize=7, label='Formiga'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='red',
               markersize=7, label='Formiga (carregando)'),
    ]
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
            salvar_matriz(matriz, f"iteracao_{fim}.jpg")
        if fim >= ITERACOES:
            salvar_matriz(matriz, "final.jpg")

        xs, ys = extrair_pontos(matriz)
        itens_plot.set_offsets(np.c_[xs, ys] if xs else np.empty((0, 2)))

        fx, fy, cx, cy = extrair_formigas(formigas)
        formigas_plot.set_offsets(np.c_[fx, fy] if fx else np.empty((0, 2)))
        carregando_plot.set_offsets(np.c_[cx, cy] if cx else np.empty((0, 2)))

        return itens_plot, formigas_plot, carregando_plot

    frames = int(ITERACOES // PASSO + 1)

    ani = animation.FuncAnimation(
        fig, update, frames=frames, interval=500, repeat=False
    )

    plt.show()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--animacao", action="store_true", help="Exibir animação em tempo real")
    args = parser.parse_args()

    os.makedirs("homo", exist_ok=True)

    criar_ambiente(TAMANHO, NUM_ITENS)

    matriz_inicial = [row[:] for row in matriz]
    salvar_matriz(matriz_inicial, "inicial.jpg")

    formigas = []
    for _ in range(NUM_FORMIGAS):
        x = random.randint(0, TAMANHO - 1)
        y = random.randint(0, TAMANHO - 1)
        formigas.append(Formiga(x, y))

    if args.animacao:
        animar(formigas)
    else:
        print("Rodando simulação sem animação...")
        simular(formigas)
        print("Concluído. Imagens salvas em homo/")


if __name__ == "__main__":
    main()
