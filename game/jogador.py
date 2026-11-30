"""Modelo do jogador e cálculo de elo (liga) a partir da pontuação."""
from dataclasses import dataclass

LIMITE_SUPERIOR = 10**9  # "infinito" prático para a última liga

# (nome, pontuação mínima, pontuação máxima) - faixas inclusivas
LIGAS = [
    ("Bronze", 0, 999),
    ("Prata", 1000, 1999),
    ("Ouro", 2000, 2999),
    ("Diamante", 3000, LIMITE_SUPERIOR),
]


def calcular_elo(pontuacao):
    """Retorna o nome da liga correspondente à pontuação."""
    for nome, minimo, maximo in LIGAS:
        if minimo <= pontuacao <= maximo:
            return nome
    return LIGAS[0][0]


def faixa_da_liga(nome):
    """Retorna (minimo, maximo) da liga pelo nome, ou None se não existir."""
    for liga, minimo, maximo in LIGAS:
        if liga.lower() == nome.strip().lower():
            return minimo, maximo
    return None


@dataclass
class Jogador:
    nickname: str
    pontuacao: int = 0
    vitorias: int = 0
    derrotas: int = 0

    @property
    def elo(self):
        # Calculado sempre a partir da pontuação: nunca fica desatualizado.
        return calcular_elo(self.pontuacao)

    @property
    def chave(self):
        """Chave composta da ABB: desempata pontuações iguais pelo nickname."""
        return (self.pontuacao, self.nickname)

    def __str__(self):
        return (f"{self.nickname:<18} {self.pontuacao:>5} pts | "
                f"{self.elo:<8} | {self.vitorias}V/{self.derrotas}D")
