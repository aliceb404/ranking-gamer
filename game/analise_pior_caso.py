"""Análise do pior caso: ABB com pontuações aleatórias vs. já ordenadas.

Uso: python analise_pior_caso.py [n1 n2 n3 ...]   (padrão: 500 1000 2000 5000)
"""
import math
import random
import sys
import time

from abb import ABB
from jogador import Jogador


def construir(pontuacoes):
    arvore = ABB()
    inicio = time.perf_counter()
    for i, pontuacao in enumerate(pontuacoes):
        arvore.inserir(Jogador(f"jogador{i}", pontuacao))
    return arvore, time.perf_counter() - inicio


def tempo_buscas(arvore, jogadores, amostra=1000):
    alvos = random.sample(jogadores, min(amostra, len(jogadores)))
    inicio = time.perf_counter()
    for j in alvos:
        arvore.buscar(j.pontuacao, j.nickname)
    return time.perf_counter() - inicio


def main():
    tamanhos = [int(x) for x in sys.argv[1:]] or [500, 1000, 2000, 5000]
    random.seed(7)

    print(f"{'n':>6} | {'cenário':<10} | {'altura':>6} | {'ideal':>5} | "
          f"{'inserção (s)':>12} | {'1000 buscas (s)':>15}")
    print("-" * 70)
    for n in tamanhos:
        pontuacoes = random.sample(range(n * 10), n)  # pontuações únicas
        for nome, dados in (("aleatório", pontuacoes), ("ordenado", sorted(pontuacoes))):
            arvore, t_ins = construir(dados)
            jogadores = list(arvore.em_ordem())
            t_busca = tempo_buscas(arvore, jogadores)
            ideal = math.ceil(math.log2(n + 1))
            print(f"{n:>6} | {nome:<10} | {arvore.altura():>6} | {ideal:>5} | "
                  f"{t_ins:>12.4f} | {t_busca:>15.5f}")
        print("-" * 70)

    print("Aleatório: altura próxima de O(log n). Ordenado: a árvore vira uma lista")
    print("encadeada (altura = n) e tudo passa a custar O(n) -> motivo de existirem")
    print("árvores balanceadas como AVL e Rubro-Negra.")


if __name__ == "__main__":
    main()
