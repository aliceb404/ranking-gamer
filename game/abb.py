"""Árvore Binária de Busca (sem balanceamento) para o ranking.

Chave de ordenação: (pontuacao, nickname) -> empates resolvidos pelo nickname.
Todas as operações são ITERATIVAS para suportar árvores degeneradas (altura
~n) sem estourar o limite de recursão do Python.
"""
from itertools import islice

from no import No


class ABB:
    def __init__(self):
        self.raiz = None
        self._tamanho = 0

    def __len__(self):
        return self._tamanho

    # ------------------------------------------------------------ inserção
    def inserir(self, jogador):
        """Insere o jogador. Retorna False se a chave já existir. O(h)."""
        novo = No(jogador)
        if self.raiz is None:
            self.raiz = novo
            self._tamanho = 1
            return True

        chave = novo.chave
        atual = self.raiz
        while True:
            if chave == atual.chave:
                return False
            if chave < atual.chave:
                if atual.esquerda is None:
                    atual.esquerda = novo
                    break
                atual = atual.esquerda
            else:
                if atual.direita is None:
                    atual.direita = novo
                    break
                atual = atual.direita
        self._tamanho += 1
        return True

    # --------------------------------------------------------------- busca
    def _localizar(self, chave):
        atual = self.raiz
        while atual is not None and atual.chave != chave:
            atual = atual.esquerda if chave < atual.chave else atual.direita
        return atual

    def buscar(self, pontuacao, nickname):
        """Busca exata pelo par (pontuacao, nickname). O(h)."""
        no = self._localizar((pontuacao, nickname))
        return no.jogador if no else None

    def minimo(self):
        """Lanterna: extrema esquerda. O(h)."""
        if self.raiz is None:
            return None
        atual = self.raiz
        while atual.esquerda is not None:
            atual = atual.esquerda
        return atual.jogador

    def maximo(self):
        """Líder: extrema direita. O(h)."""
        if self.raiz is None:
            return None
        atual = self.raiz
        while atual.direita is not None:
            atual = atual.direita
        return atual.jogador

    # ------------------------------------------------------------- remoção
    def remover(self, pontuacao, nickname):
        """Remove o par (pontuacao, nickname). Retorna o jogador ou None. O(h).

        Casos: folha, um filho, dois filhos (substitui pelo sucessor em-ordem,
        o menor nó da subárvore direita).
        """
        chave = (pontuacao, nickname)
        pai = None
        atual = self.raiz
        while atual is not None and atual.chave != chave:
            pai = atual
            atual = atual.esquerda if chave < atual.chave else atual.direita
        if atual is None:
            return None

        removido = atual.jogador

        if atual.esquerda is not None and atual.direita is not None:
            # Dois filhos: acha o sucessor (mínimo da subárvore direita)
            pai_suc = atual
            suc = atual.direita
            while suc.esquerda is not None:
                pai_suc = suc
                suc = suc.esquerda
            # O nó atual passa a guardar os dados do sucessor...
            atual.jogador = suc.jogador
            atual.chave = suc.chave
            # ...e o sucessor (que não tem filho esquerdo) é desligado.
            filho = suc.direita
            if pai_suc.esquerda is suc:
                pai_suc.esquerda = filho
            else:
                pai_suc.direita = filho
        else:
            # Folha ou um filho
            filho = atual.esquerda if atual.esquerda is not None else atual.direita
            if pai is None:
                self.raiz = filho
            elif pai.esquerda is atual:
                pai.esquerda = filho
            else:
                pai.direita = filho

        self._tamanho -= 1
        return removido

    # ---------------------------------------------------------- percursos
    def em_ordem(self):
        """Gerador em ordem crescente de pontuação. O(n) no total."""
        pilha = []
        atual = self.raiz
        while pilha or atual is not None:
            while atual is not None:
                pilha.append(atual)
                atual = atual.esquerda
            atual = pilha.pop()
            yield atual.jogador
            atual = atual.direita

    def em_ordem_invertido(self):
        """Gerador Direita -> Raiz -> Esquerda (maior pontuação primeiro)."""
        pilha = []
        atual = self.raiz
        while pilha or atual is not None:
            while atual is not None:
                pilha.append(atual)
                atual = atual.direita
            atual = pilha.pop()
            yield atual.jogador
            atual = atual.esquerda

    def top_n(self, n):
        """Os N melhores jogadores. O(h + N): o gerador é lazy e para no N."""
        return list(islice(self.em_ordem_invertido(), max(0, n)))

    def intervalo(self, minimo, maximo):
        """Jogadores com minimo <= pontuacao <= maximo, em ordem crescente.

        Poda subárvores fora dos limites: O(h + k).
        """
        resultado = []
        pilha = []
        atual = self.raiz
        while pilha or atual is not None:
            while atual is not None:
                if atual.chave[0] >= minimo:
                    pilha.append(atual)
                    atual = atual.esquerda
                else:
                    # nó abaixo do limite: toda a subárvore esquerda também
                    atual = atual.direita
            if not pilha:
                break
            no = pilha.pop()
            if no.chave[0] > maximo:
                break  # tudo que vem depois é ainda maior
            resultado.append(no.jogador)
            atual = no.direita
        return resultado

    # ---------------------------------------------- predecessor / sucessor
    def predecessor(self, chave):
        """Maior jogador com chave estritamente menor que 'chave'. O(h).

        'chave' não precisa existir na árvore.
        """
        candidato = None
        atual = self.raiz
        while atual is not None:
            if atual.chave < chave:
                candidato = atual
                atual = atual.direita
            else:
                atual = atual.esquerda
        return candidato.jogador if candidato else None

    def sucessor(self, chave):
        """Menor jogador com chave estritamente maior que 'chave'. O(h)."""
        candidato = None
        atual = self.raiz
        while atual is not None:
            if atual.chave > chave:
                candidato = atual
                atual = atual.esquerda
            else:
                atual = atual.direita
        return candidato.jogador if candidato else None

    # ------------------------------------------------------------ métricas
    def altura(self):
        """Número de níveis da árvore (vazia = 0, só raiz = 1). O(n)."""
        if self.raiz is None:
            return 0
        maior = 0
        pilha = [(self.raiz, 1)]
        while pilha:
            no, nivel = pilha.pop()
            if nivel > maior:
                maior = nivel
            if no.esquerda is not None:
                pilha.append((no.esquerda, nivel + 1))
            if no.direita is not None:
                pilha.append((no.direita, nivel + 1))
        return maior
