"""Camada de sistema: regras do ranking em cima da ABB."""
import csv

from abb import ABB
from jogador import Jogador, faixa_da_liga


class Ranking:
    PONTOS_PARTIDA = 25

    def __init__(self, usar_hash=True):
        """usar_hash=True  -> índice auxiliar nickname -> pontuacao (busca O(1)
                              para achar a chave, depois O(log n) na ABB).
           usar_hash=False -> ABB pura: buscar por nickname percorre a árvore, O(n).
        """
        self.arvore = ABB()
        self.usar_hash = usar_hash
        self._indice = {}  # nickname -> pontuacao atual

    def __len__(self):
        return len(self.arvore)

    # ---------------------------------------------------------- consultas
    def buscar(self, nickname):
        if self.usar_hash:
            pontuacao = self._indice.get(nickname)
            if pontuacao is None:
                return None
            return self.arvore.buscar(pontuacao, nickname)
        for jogador in self.arvore.em_ordem():  # O(n)
            if jogador.nickname == nickname:
                return jogador
        return None

    def top_n(self, n):
        return self.arvore.top_n(n)

    def lider(self):
        return self.arvore.maximo()

    def lanterna(self):
        return self.arvore.minimo()

    def faixa(self, minimo, maximo):
        return self.arvore.intervalo(minimo, maximo)

    def liga(self, nome):
        limites = faixa_da_liga(nome)
        if limites is None:
            return None
        return self.arvore.intervalo(*limites)

    def oponente_proximo(self, nickname):
        """Matchmaking: vizinho (predecessor ou sucessor) com menor diferença."""
        jogador = self.buscar(nickname)
        if jogador is None:
            return None
        anterior = self.arvore.predecessor(jogador.chave)
        proximo = self.arvore.sucessor(jogador.chave)
        if anterior is None:
            return proximo
        if proximo is None:
            return anterior
        dif_ant = jogador.pontuacao - anterior.pontuacao
        dif_prox = proximo.pontuacao - jogador.pontuacao
        return anterior if dif_ant <= dif_prox else proximo

    # ---------------------------------------------------------- alterações
    def cadastrar(self, nickname, pontuacao=0, vitorias=0, derrotas=0):
        """Retorna False se o nickname já existir."""
        nickname = nickname.strip()
        if not nickname:
            raise ValueError("nickname vazio")
        if pontuacao < 0:
            raise ValueError("pontuação não pode ser negativa")
        if self.buscar(nickname) is not None:
            return False
        jogador = Jogador(nickname, pontuacao, vitorias, derrotas)
        self.arvore.inserir(jogador)
        if self.usar_hash:
            self._indice[nickname] = pontuacao
        return True

    def remover(self, nickname):
        """Banir/excluir jogador."""
        jogador = self.buscar(nickname)
        if jogador is None:
            return False
        self.arvore.remover(jogador.pontuacao, jogador.nickname)
        self._indice.pop(nickname, None)
        return True

    def atualizar_pontuacao(self, nickname, nova_pontuacao):
        """NUNCA altera a pontuação com o nó na árvore:
        remove da posição antiga -> altera -> reinsere na posição correta."""
        if nova_pontuacao < 0:
            raise ValueError("pontuação não pode ser negativa")
        jogador = self.buscar(nickname)
        if jogador is None:
            return None
        self.arvore.remover(jogador.pontuacao, jogador.nickname)
        jogador.pontuacao = nova_pontuacao
        self.arvore.inserir(jogador)
        if self.usar_hash:
            self._indice[nickname] = nova_pontuacao
        return jogador

    def simular_partida(self, vencedor, perdedor, pontos=PONTOS_PARTIDA):
        """Vencedor ganha 'pontos', perdedor perde 'pontos' (mínimo 0)."""
        if vencedor == perdedor:
            raise ValueError("vencedor e perdedor devem ser diferentes")
        v = self.buscar(vencedor)
        p = self.buscar(perdedor)
        if v is None or p is None:
            return None
        v.vitorias += 1   # não são campos-chave: podem mudar direto
        p.derrotas += 1
        self.atualizar_pontuacao(vencedor, v.pontuacao + pontos)
        self.atualizar_pontuacao(perdedor, max(0, p.pontuacao - pontos))
        return v, p

    # --------------------------------------------------------------- carga
    def carregar_csv(self, caminho):
        """Carrega nickname,pontuacao,vitorias,derrotas. Retorna (lidos, ignorados)."""
        lidos = ignorados = 0
        with open(caminho, newline="", encoding="utf-8") as arquivo:
            for linha in csv.DictReader(arquivo):
                try:
                    ok = self.cadastrar(
                        linha["nickname"],
                        int(linha["pontuacao"]),
                        int(linha.get("vitorias") or 0),
                        int(linha.get("derrotas") or 0),
                    )
                except (ValueError, KeyError, TypeError):
                    ok = False
                if ok:
                    lidos += 1
                else:
                    ignorados += 1
        return lidos, ignorados
