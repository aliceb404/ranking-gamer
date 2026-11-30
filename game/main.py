"""Sistema de classificação dinâmica de jogos competitivos (ABB).

Execute: python main.py
"""
import os

from jogador import LIGAS, faixa_da_liga
from ranking import Ranking

USAR_HASH = True          # False = ABB pura (busca por nickname em O(n))
ARQUIVO_CSV = "jogadores.csv"
LIMITE_EXIBICAO = 20

MENU = """
========== RANKING COMPETITIVO (ABB) ==========
 1. Cadastrar jogador
 2. Exibir Top N
 3. Ver líder e lanterna
 4. Filtrar por Elo/Liga ou faixa de pontos
 5. Simular partida
 6. Atualizar pontos manualmente
 7. Banir / excluir jogador
 8. Matchmaking (oponente mais próximo)
 9. Buscar jogador por nickname
10. Relatório de ligas
11. Estatísticas da árvore
 0. Sair
"""


def ler_inteiro(mensagem, minimo=None):
    while True:
        try:
            valor = int(input(mensagem).strip())
        except ValueError:
            print("  Digite um número inteiro.")
            continue
        if minimo is not None and valor < minimo:
            print(f"  O valor mínimo é {minimo}.")
            continue
        return valor


def ler_texto(mensagem):
    while True:
        texto = input(mensagem).strip()
        if texto:
            return texto
        print("  Entrada vazia.")


def mostrar(jogadores, numerar=True, limite=LIMITE_EXIBICAO):
    if not jogadores:
        print("  (nenhum jogador)")
        return
    for posicao, jogador in enumerate(jogadores[:limite], start=1):
        prefixo = f"{posicao:>3}. " if numerar else "  "
        print(prefixo + str(jogador))
    if len(jogadores) > limite:
        print(f"  ... e mais {len(jogadores) - limite} jogador(es)")


def opcao_cadastrar(r):
    nick = ler_texto("Nickname: ")
    pontos = ler_inteiro("Pontuação inicial: ", 0)
    print("  Cadastrado!" if r.cadastrar(nick, pontos) else "  Nickname já existe.")


def opcao_top_n(r):
    n = ler_inteiro("Quantos jogadores (N)? ", 1)
    mostrar(r.top_n(n), limite=n)


def opcao_lider_lanterna(r):
    if len(r) == 0:
        print("  Ranking vazio.")
        return
    print("  Líder:    ", r.lider())
    print("  Lanterna: ", r.lanterna())


def opcao_filtrar(r):
    print("  1) Por liga   2) Faixa personalizada")
    if ler_inteiro("  Escolha: ", 1) == 1:
        print("  Ligas:", ", ".join(
            f"{n} ({a}+)" if b >= 10**6 else f"{n} ({a}-{b})" for n, a, b in LIGAS))
        nome = ler_texto("  Liga: ")
        resultado = r.liga(nome)
        if resultado is None:
            print("  Liga inexistente.")
            return
    else:
        minimo = ler_inteiro("  Pontuação mínima: ", 0)
        maximo = ler_inteiro("  Pontuação máxima: ", minimo)
        resultado = r.faixa(minimo, maximo)
    print(f"  {len(resultado)} jogador(es) encontrado(s) (maiores primeiro):")
    mostrar(resultado[::-1])


def opcao_simular(r):
    venc = ler_texto("Nickname do vencedor: ")
    perd = ler_texto("Nickname do perdedor: ")
    try:
        resultado = r.simular_partida(venc, perd)
    except ValueError as erro:
        print(f"  {erro}")
        return
    if resultado is None:
        print("  Jogador não encontrado.")
        return
    v, p = resultado
    print(f"  {v}\n  {p}")


def opcao_atualizar(r):
    nick = ler_texto("Nickname: ")
    nova = ler_inteiro("Nova pontuação: ", 0)
    jogador = r.atualizar_pontuacao(nick, nova)
    print(f"  {jogador}" if jogador else "  Jogador não encontrado.")


def opcao_banir(r):
    nick = ler_texto("Nickname a banir: ")
    print("  Jogador removido." if r.remover(nick) else "  Jogador não encontrado.")


def opcao_matchmaking(r):
    nick = ler_texto("Nickname: ")
    jogador = r.buscar(nick)
    if jogador is None:
        print("  Jogador não encontrado.")
        return
    oponente = r.oponente_proximo(nick)
    if oponente is None:
        print("  Não há outro jogador no ranking.")
        return
    print(f"  Você:      {jogador}")
    print(f"  Oponente:  {oponente}")
    print(f"  Diferença: {abs(jogador.pontuacao - oponente.pontuacao)} pts")


def opcao_buscar(r):
    jogador = r.buscar(ler_texto("Nickname: "))
    print(f"  {jogador}" if jogador else "  Jogador não encontrado.")


def opcao_ligas(r):
    for nome, minimo, maximo in LIGAS:
        jogadores = r.faixa(minimo, maximo)
        faixa = f"{minimo}+" if maximo >= 10**6 else f"{minimo}-{maximo}"
        print(f"\n  {nome} ({faixa}): {len(jogadores)} jogador(es)")
        mostrar(jogadores[::-1], limite=3)


def opcao_estatisticas(r):
    n = len(r)
    print(f"  Jogadores: {n}")
    print(f"  Altura da árvore: {r.arvore.altura()} níveis")
    if n:
        import math
        print(f"  Altura ideal (balanceada): {math.ceil(math.log2(n + 1))} níveis")


ACOES = {
    1: opcao_cadastrar, 2: opcao_top_n, 3: opcao_lider_lanterna,
    4: opcao_filtrar, 5: opcao_simular, 6: opcao_atualizar,
    7: opcao_banir, 8: opcao_matchmaking, 9: opcao_buscar,
    10: opcao_ligas, 11: opcao_estatisticas,
}


def main():
    ranking = Ranking(usar_hash=USAR_HASH)
    caminho = os.path.join(os.path.dirname(os.path.abspath(__file__)), ARQUIVO_CSV)
    if os.path.exists(caminho):
        lidos, ignorados = ranking.carregar_csv(caminho)
        print(f"Carregados {lidos} jogadores de {ARQUIVO_CSV} ({ignorados} ignorados).")
    else:
        print(f"{ARQUIVO_CSV} não encontrado. Rode 'python gerar_dados.py' para criá-lo.")

    try:
        while True:
            print(MENU)
            opcao = ler_inteiro("Opção: ")
            if opcao == 0:
                break
            acao = ACOES.get(opcao)
            if acao is None:
                print("  Opção inválida.")
                continue
            acao(ranking)
    except (EOFError, KeyboardInterrupt):
        print()
    print("Até a próxima!")


if __name__ == "__main__":
    main()
