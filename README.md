# Ranking de Jogadores — Árvore Binária de Busca

Projeto da disciplina de **Estruturas de Dados** (UFPA) — prof. Lídio Campos.

**Discentes:** João Victor R. Lisboa · Alice Barros · João Emannuel Neves

## O problema

Jogos competitivos precisam de um ranking que muda o tempo todo: jogadores
entram, ganham e perdem pontos, sobem e descem de liga e às vezes são banidos.
O sistema precisa responder rápido a perguntas como "quem são os 10 melhores?",
"quem está na liga Ouro?" e "qual oponente tem a pontuação mais próxima da minha?".

## Estruturas de dados

| Estrutura | Onde | Papel |
|---|---|---|
| **Árvore Binária de Busca** (implementada do zero) | `game/abb.py`, `game/no.py` | Mantém os jogadores sempre ordenados por pontuação. |
| Tabela hash (`dict` do Python) | `game/ranking.py` | Índice `nickname → pontuação`, para achar a chave de um jogador pelo nome em O(1). |

**Chave da ABB:** o par `(pontuação, nickname)`. Jogadores com a mesma pontuação
são desempatados pelo nickname, então nenhuma chave se repete.

**Por que atualizar pontos é remover + reinserir:** a posição do nó depende da
chave. Se a pontuação mudasse com o nó dentro da árvore, ele ficaria no lugar
errado e a busca deixaria de encontrá-lo.

### Operações e custos (h = altura da árvore)

| Operação | Como funciona | Custo |
|---|---|---|
| Inserir | desce da raiz comparando a chave | O(h) |
| Buscar por nickname | hash dá a pontuação + descida na ABB | O(1) + O(h) |
| Remover | casos: folha, um filho, dois filhos (sucessor em ordem) | O(h) |
| Atualizar pontos / simular partida | remover + reinserir | O(h) |
| Líder / lanterna | nó mais à direita / mais à esquerda | O(h) |
| Top N | percurso em ordem invertido, parando no N-ésimo | O(h + N) |
| Filtrar por liga ou faixa | busca por intervalo, pulando subárvores fora da faixa | O(h + k) |
| Matchmaking | predecessor ou sucessor em ordem mais próximo | O(h) |

### Limitação

A ABB não se balanceia. Com dados aleatórios a altura fica perto de log₂ n; com
pontuações inseridas já em ordem, ela vira uma lista encadeada (altura = n) e tudo
passa a custar O(n). O script `analise_pior_caso.py` e o botão "Pior caso" da
interface mostram isso. A melhoria natural seria usar uma árvore balanceada (AVL ou
Rubro-Negra). As operações da ABB são iterativas justamente para não estourar o
limite de recursão do Python nesse pior caso.

## Como executar

Requisitos: Python 3.10 ou mais recente. Nenhuma biblioteca externa.

```bash
cd game
python interface.py          # interface gráfica (Tkinter)
python main.py               # versão em menu no terminal
python -m unittest -v        # testes
python analise_pior_caso.py  # comparação: inserção aleatória x ordenada
python gerar_dados.py 500    # gera um novo jogadores.csv
```

No Windows, se `python` não for reconhecido, use `py`. No Linux, se faltar o
Tkinter: `sudo apt install python3-tk`.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `game/no.py` | Nó da ABB |
| `game/abb.py` | Árvore Binária de Busca |
| `game/jogador.py` | Jogador e cálculo da liga |
| `game/ranking.py` | Regras do ranking sobre a ABB + índice hash |
| `game/interface.py` | Interface gráfica que desenha a árvore e o caminho de cada operação |
| `game/main.py` | Menu no terminal |
| `game/test_abb.py` | Testes (inserção, empates, remoção, percursos, casos-limite) |
| `game/analise_pior_caso.py` | Altura e tempo: dados aleatórios x ordenados |
| `game/gerar_dados.py` | Gera jogadores fictícios em CSV |

## Referências

- Slides da disciplina: Árvores Binárias de Busca e Busca Digital (prof. Lídio Campos).
- CORMEN, T. H. et al. *Algoritmos: Teoria e Prática*. Tradução da 2. ed. Campus, 2016.
- ZIVIANI, N. *Projeto de Algoritmos com Implementações em Pascal e C*. 4. ed. Pioneira Thomson Learning, 2009.
- Documentação do Python: `tkinter`, `csv`, `unittest`.
