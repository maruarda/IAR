# Simulação de Agrupamento por Formigas Artificiais

Este projeto implementa o algoritmo de agrupamento inspirado no comportamento de formigas, proposto por Lumer & Faieta (1994). Existem dois arquivos principais, cada um com uma variação do algoritmo.

---

## Visão Geral do Algoritmo

O algoritmo simula formigas que se movem aleatoriamente por uma grade bidimensional. Cada formiga pode **pegar** ou **largar** itens com base em probabilidades calculadas a partir do ambiente local. Com o tempo, esse comportamento emergente faz com que itens semelhantes (ou simplesmente itens quaisquer) se agrupem espontaneamente.

A ideia central é simples:
- Uma formiga **pega** um item quando ele está **isolado** (baixa densidade/similaridade local).
- Uma formiga **larga** um item quando está em uma região com **muitos itens parecidos** (alta densidade/similaridade local).

---

## Estrutura de Arquivos

```
projeto/
├── fu.py          # Agrupamento por densidade (itens sem atributos)
├── grupos.py      # Agrupamento por similaridade (itens com grupos e coordenadas)
├── homo/          # Imagens geradas pelo fu.py
├── hetero/        # Imagens geradas pelo grupos.py
└── grupoX.txt     # Arquivo de dados de entrada para grupos.py
```

---

## `fu.py` — Agrupamento por Densidade

### O que faz

Distribui itens genéricos aleatoriamente na grade e usa formigas para agrupá-los com base apenas na **densidade local**, ou seja, na quantidade de itens ao redor de cada célula. Não há distinção entre tipos de item — todos são iguais. O resultado é uma distribuição mais compacta e agrupada.

As imagens geradas são salvas na pasta `homo/`.

---

### Parâmetros

| Parâmetro | Valor padrão | Descrição |
|---|---|---|
| `TAMANHO` | 50 | Dimensão da grade (50×50 células) |
| `NUM_ITENS` | 600 | Quantidade de itens colocados na grade |
| `RVISAO` | 1 | Raio de visão da formiga (janela 3×3 ao redor) |
| `NUM_FORMIGAS` | 50 | Número de formigas na simulação |
| `ITERACOES` | 500000 | Total de passos da simulação |
| `PASSO` | 1000 | Iterações executadas por quadro (apenas no modo animação) |
| `K1` | 0.1 | Constante que controla a sensibilidade para pegar |
| `K2` | 0.3 | Constante que controla a sensibilidade para largar |

---

### Classes

#### `Formiga`
Representa uma formiga na grade.

| Atributo | Tipo | Descrição |
|---|---|---|
| `x`, `y` | int | Posição atual na grade |
| `carregando` | bool | Se está carregando um item |
| `item` | int ou None | O item carregado (valor `1`) |

---

### Funções

#### `densidade(x, y)`
Calcula a proporção de células ocupadas na vizinhança de `(x, y)`, excluindo a própria célula.

```
vizinhança 3×3 → 8 células ao redor
densidade = itens_encontrados / 8
```

Retorna um valor entre `0.0` (vazio ao redor) e `1.0` (todos os vizinhos ocupados).

---

#### `pegar(formiga)`
Decide se a formiga pega o item na sua posição atual.

```
f = densidade(x, y)
p = (K1 / (K1 + f))²
```

- Quando `f` é baixo (item isolado) → `p` se aproxima de 1 → formiga quase certamente pega.
- Quando `f` é alto (muitos vizinhos) → `p` se aproxima de 0 → formiga raramente pega.

Se `p > random()`, o item é removido da grade e armazenado na formiga.

---

#### `largar(formiga)`
Decide se a formiga larga o item que está carregando.

```
f = densidade(x, y)
p = (f / (K2 + f))²
```

- Quando `f` é alto (região densa) → `p` se aproxima de 1 → formiga quase certamente larga.
- Quando `f` é baixo (região vazia) → `p` se aproxima de 0 → formiga raramente larga.

Se `p > random()`, o item é depositado na célula atual.

> **Nota:** ao contrário do `grupos.py`, aqui a densidade não depende de atributos do item — apenas da presença ou ausência de itens vizinhos. Por isso, não é necessário colocar o item temporariamente na grade antes de calcular.

---

#### `mover(formiga)`
Move a formiga um passo em uma das quatro direções (cima, baixo, esquerda, direita), escolhida aleatoriamente. A grade é **toroidal** — a formiga que sai por uma borda reaparece na borda oposta.

---

#### `criar_ambiente(tamanho, num_itens)`
Preenche a grade com `num_itens` itens em posições aleatórias, garantindo que não haja sobreposição (cada célula recebe no máximo um item).

---

#### `extrair_pontos(m)`
Percorre a matriz e retorna listas de coordenadas `x` e `y` de todas as células ocupadas, prontas para plotagem.

---

#### `extrair_formigas(formigas)`
Separa as formigas em dois grupos:
- `fx, fy`: formigas vazias (plotadas em preto)
- `cx, cy`: formigas carregando item (plotadas em vermelho)

---

#### `salvar_matriz(m, nome)`
Gera e salva uma imagem estática da grade no momento atual. O arquivo é salvo em `homo/nome`. A imagem inclui a legenda à direita.

---

#### `simular(formigas)`
Executa a simulação completa sem abrir janela gráfica. Itera `ITERACOES` vezes, aplicando `mover`, `pegar` e `largar` para cada formiga. Imprime o progresso no terminal a cada 50.000 iterações e salva imagens nos mesmos marcos da animação.

---

#### `animar(formigas)`
Abre a janela de animação e executa a simulação em tempo real.

A cada quadro (`frame`):
1. Executa `PASSO` iterações da simulação.
2. Cada formiga: move → tenta pegar (se vazia e há item) ou largar (se carregando e célula vazia).
3. Atualiza o gráfico com as posições atuais dos itens e formigas.
4. Nos marcos de 20%, 40%, 60% e 80% das iterações, salva uma imagem em `homo/`.
5. Ao final, salva `homo/final.jpg`.

---

#### `main()`
Ponto de entrada do programa:
1. Lê o argumento `--animacao` da linha de comando.
2. Cria a pasta `homo/` se não existir.
3. Preenche a grade com os itens.
4. Salva o estado inicial como `homo/inicial.jpg`.
5. Cria as formigas em posições aleatórias.
6. Chama `animar()` se `--animacao` foi passado, ou `simular()` caso contrário.

---

### Imagens geradas (`homo/`)

| Arquivo | Momento |
|---|---|
| `inicial.jpg` | Estado inicial (itens distribuídos aleatoriamente) |
| `iteracao_100000.jpg` | 20% das iterações |
| `iteracao_200000.jpg` | 40% das iterações |
| `iteracao_300000.jpg` | 60% das iterações |
| `iteracao_400000.jpg` | 80% das iterações |
| `final.jpg` | Estado final após 500000 iterações |

---

---

## `grupos.py` — Agrupamento por Similaridade

### O que faz

Lê um arquivo `.txt` com pontos de dados que possuem **coordenadas reais** (`x`, `y`) e um **rótulo de grupo** (`g`). Esses pontos são posicionados aleatoriamente na grade e as formigas os agrupam com base na **similaridade entre os atributos originais** dos itens — itens do mesmo grupo ou com coordenadas próximas tendem a se juntar.

As imagens geradas são salvas na pasta `hetero/`.

---

### Formato do arquivo de entrada

O arquivo `.txt` (ex: `grupo4.txt`) tem uma linha por item, com três valores separados por espaço:

```
# comentários começam com #
x   y   grupo
1.2 3.4 1
5.6 7.8 2
...
```

- `x`, `y`: coordenadas originais do dado (usadas para calcular similaridade)
- `grupo`: rótulo inteiro que define a cor na visualização (1 a 15)

---

### Parâmetros

| Parâmetro | Valor padrão | Descrição |
|---|---|---|
| `TAMANHO` | 50 | Dimensão da grade (50×50 células) |
| `RVISAO` | 1 | Raio de visão da formiga (janela 3×3) |
| `NUM_FORMIGAS` | 50 | Número de formigas |
| `ITERACOES` | 500000 | Total de iterações |
| `PASSO` | 1000 | Iterações por quadro (apenas no modo animação) |
| `K1` | 0.1 | Constante de sensibilidade para pegar |
| `K2` | 0.3 | Constante de sensibilidade para largar |
| `CORES` | dict | Mapeamento de grupo (1–15) para cor hexadecimal |

---

### Classes

#### `Item`
Representa um dado carregado por uma formiga ou depositado na grade.

| Atributo | Tipo | Descrição |
|---|---|---|
| `grupo` | int | Rótulo do grupo (define a cor) |
| `x` | float | Coordenada original X do dado |
| `y` | float | Coordenada original Y do dado |

> As coordenadas `x` e `y` do `Item` **não são a posição na grade** — são os valores originais do arquivo de dados, usados para calcular a distância entre itens.

#### `Formiga`
Idêntica ao `fu.py`: posição na grade, flag `carregando` e referência ao `item` transportado.

---

### Funções

#### `carregar_txt(nome)`
Lê o arquivo de dados linha a linha, ignorando comentários (`#`) e linhas vazias. Retorna uma lista de tuplas `(x, y, grupo)`.

---

#### `dist(a, b)`
Calcula a distância euclidiana entre os atributos originais de dois itens:

```
dist(a, b) = √((a.x - b.x)² + (a.y - b.y)²)
```

Quanto menor a distância, mais parecidos são os dois itens.

---

#### `similaridade(x, y)`
Mede o quão bem integrado está o item na posição `(x, y)` da grade em relação aos seus vizinhos.

Para cada vizinho presente na janela `RVISAO`:
```
contribuição = 1 / dist(item_central, vizinho)
```

Vizinhos mais parecidos (distância pequena) contribuem mais. A soma é normalizada pelo total de vizinhos verificados:

```
f = Σ(1/dist) / total_vizinhos_verificados
```

- `f = 0`: item isolado ou sem vizinhos
- `f alto`: item rodeado por itens muito parecidos

---

#### `pegar(formiga)`
Mesma lógica do `fu.py`, mas usa `similaridade` em vez de `densidade`:

```
f = similaridade(x, y)
p = (K1 / (K1 + f))²
```

Item isolado → alta probabilidade de ser pego. Item bem agrupado → baixa probabilidade.

---

#### `largar(formiga)`
Antes de calcular a similaridade, o item é **colocado temporariamente** na célula atual:

```python
matriz[x][y] = formiga.item       # coloca temporariamente
f = similaridade(x, y)            # calcula com o item presente
# decide largar ou desfaz
```

Isso é necessário porque `similaridade` verifica `matriz[x][y]` — sem o item na célula, retornaria 0 e a formiga nunca largaria.

```
p = (f / (K2 + f))²
```

Se decidir não largar, o item é removido da célula novamente. Se largar, permanece.

---

#### `mover(formiga)`
Idêntico ao `fu.py`: movimento aleatório em uma das quatro direções, com grade toroidal.

---

#### `criar_ambiente(arquivo)`
Lê os dados do arquivo `.txt` e posiciona cada item em uma célula aleatória vazia da grade. A posição na grade é aleatória — os valores `x` e `y` do arquivo ficam armazenados nos atributos do `Item` para uso na similaridade.

---

#### `extrair_pontos(m)`
Percorre a matriz e retorna coordenadas de plotagem e a cor de cada item (baseada no `grupo`).

---

#### `extrair_formigas(formigas)`
Separa formigas vazias (preto) de formigas carregando (vermelho).

---

#### `grupos_presentes()`
Varre a matriz e retorna a lista ordenada dos grupos que aparecem nos dados, usada para montar a legenda apenas com as cores relevantes.

---

#### `salvar_matriz(m, nome, grupos)`
Gera e salva uma imagem estática em `hetero/nome`. Inclui a legenda com as cores de cada grupo presente à direita do gráfico.

---

#### `simular(grupos, formigas)`
Executa a simulação completa sem abrir janela gráfica. Itera `ITERACOES` vezes, aplicando `mover`, `pegar` e `largar` para cada formiga. Imprime o progresso no terminal a cada 50.000 iterações e salva imagens nos mesmos marcos da animação.

---

#### `animar(grupos, formigas)`
Abre a janela de animação. Lógica idêntica ao `fu.py`, com a adição de que a legenda exibe as cores dos grupos de dados além dos símbolos das formigas.

Marcos de salvamento automático: 20%, 40%, 60%, 80% e 100% das iterações.

---

#### `main()`
1. Lê o argumento `--animacao` da linha de comando.
2. Cria a pasta `hetero/` se não existir.
3. Lê os dados do arquivo `.txt` e preenche a grade.
4. Detecta os grupos presentes.
5. Salva o estado inicial como `hetero/matriz_inicial.png`.
6. Cria formigas em posições aleatórias.
7. Chama `animar()` se `--animacao` foi passado, ou `simular()` caso contrário.

---

### Imagens geradas (`hetero/`)

| Arquivo | Momento |
|---|---|
| `matriz_inicial.png` | Estado inicial (itens distribuídos aleatoriamente) |
| `matriz_100000.png` | 20% das iterações |
| `matriz_200000.png` | 40% das iterações |
| `matriz_300000.png` | 60% das iterações |
| `matriz_400000.png` | 80% das iterações |
| `matriz_final.png` | Estado final após 500000 iterações |

---

## Diferença entre os dois algoritmos

| Aspecto | `fu.py` | `grupos.py` |
|---|---|---|
| Critério de agrupamento | Densidade local (quantidade de vizinhos) | Similaridade (distância entre atributos originais) |
| Itens | Genéricos (valor `1`) | Dados com coordenadas e grupo |
| Entrada de dados | Geração aleatória interna | Arquivo `.txt` externo |
| Distinção de grupos | Não há — todos os itens são iguais | Cada grupo tem uma cor diferente |
| Resultado esperado | Itens formam aglomerados compactos | Itens do mesmo grupo se aproximam |
| Pasta de saída | `homo/` | `hetero/` |

---

## Como executar

Ambos os scripts aceitam o argumento opcional `--animacao`:

```bash
# Sem animação — roda a simulação completa e salva apenas as imagens (mais rápido)
python fu.py
python grupos.py

# Com animação — abre a janela gráfica em tempo real
python fu.py --animacao
python grupos.py --animacao
```

No modo sem animação, o terminal exibe o progresso:

```
Rodando simulação sem animação...
  50000/500000 iterações
  100000/500000 iterações
  ...
Concluído. Imagens salvas em homo/
```

### Dependências

```bash
pip install matplotlib numpy
```

---

## Visualização

### Modo com animação (`--animacao`)

Uma janela gráfica é aberta mostrando a simulação em tempo real:

- **Estrelas coloridas**: itens na grade (no `grupos.py`, cada cor representa um grupo)
- **Pontos pretos**: formigas sem item
- **Pontos vermelhos**: formigas carregando um item

A legenda fica posicionada à direita do gráfico.

### Modo sem animação (padrão)

Nenhuma janela é aberta. A simulação roda mais rapidamente e as imagens são salvas diretamente nas pastas `homo/` ou `hetero/` nos mesmos marcos de iteração.
