"""Gera um CSV com jogadores simulados.

Uso: python gerar_dados.py [quantidade=500] [arquivo=jogadores.csv]
"""
import csv
import random
import sys

PREFIXOS = ["Dark", "Shadow", "Fire", "Ice", "Storm", "Neo", "Cyber", "Alpha",
            "Turbo", "Ninja", "Sniper", "Ghost", "Pixel", "Mega", "Hyper",
            "Acai", "Boto", "Caboclo", "Tucuma", "Belem"]
SUFIXOS = ["Wolf", "Dragon", "Hunter", "King", "Master", "Killer", "Fox",
           "Rider", "Slayer", "Lord", "Eagle", "Tiger", "Knight", "Titan",
           "Mage", "Samurai", "Phantom", "Viper", "Raven", "Boss"]


def gerar(quantidade=500, caminho="jogadores.csv", semente=42):
    rnd = random.Random(semente)
    usados = set()
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["nickname", "pontuacao", "vitorias", "derrotas"])
        while len(usados) < quantidade:
            nick = f"{rnd.choice(PREFIXOS)}{rnd.choice(SUFIXOS)}{rnd.randint(1, 999)}"
            if nick in usados:
                continue
            usados.add(nick)
            pontuacao = int(min(4500, max(0, rnd.gauss(1800, 900))))
            partidas = rnd.randint(5, 300)
            vitorias = int(partidas * rnd.uniform(0.3, 0.7))
            escritor.writerow([nick, pontuacao, vitorias, partidas - vitorias])
    return caminho


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    destino = sys.argv[2] if len(sys.argv) > 2 else "jogadores.csv"
    gerar(n, destino)
    print(f"{n} jogadores gerados em {destino}")
