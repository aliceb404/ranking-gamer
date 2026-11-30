"""Nó da Árvore Binária de Busca."""


class No:
    __slots__ = ("jogador", "chave", "esquerda", "direita")

    def __init__(self, jogador):
        self.jogador = jogador
        # A chave é "congelada" na inserção. Mudar a pontuação do jogador NÃO
        # muda a posição do nó: é preciso remover e reinserir (ver Ranking).
        self.chave = jogador.chave
        self.esquerda = None
        self.direita = None
