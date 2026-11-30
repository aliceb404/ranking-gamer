"""Testes da ABB e do Ranking. Execute: python -m unittest -v"""
import random
import unittest

from abb import ABB
from jogador import Jogador, calcular_elo
from ranking import Ranking


def j(pontos, nick=None):
    return Jogador(nick or f"j{pontos}", pontos)


def arvore_de(*pontos):
    arv = ABB()
    for p in pontos:
        arv.inserir(j(p))
    return arv


def pontos(arv):
    return [x.pontuacao for x in arv.em_ordem()]


def invariante_ok(arv):
    chaves = [x.chave for x in arv.em_ordem()]
    return chaves == sorted(chaves) and len(set(chaves)) == len(chaves) == len(arv)


class TestInsercaoEEmpates(unittest.TestCase):
    def test_empate_desempata_por_nickname(self):
        arv = ABB()
        arv.inserir(Jogador("Zeca", 1500))
        arv.inserir(Jogador("Ana", 1500))
        arv.inserir(Jogador("Bia", 1500))
        self.assertEqual([x.nickname for x in arv.em_ordem()], ["Ana", "Bia", "Zeca"])

    def test_chave_duplicada_rejeitada(self):
        arv = ABB()
        self.assertTrue(arv.inserir(Jogador("Ana", 100)))
        self.assertFalse(arv.inserir(Jogador("Ana", 100)))
        self.assertEqual(len(arv), 1)

    def test_buscar(self):
        arv = arvore_de(50, 30, 70)
        self.assertEqual(arv.buscar(30, "j30").nickname, "j30")
        self.assertIsNone(arv.buscar(31, "j31"))


class TestRemocao(unittest.TestCase):
    def setUp(self):
        #         50
        #       /    \
        #     30      70
        #    /  \    /  \
        #  20   40  60   80
        self.arv = arvore_de(50, 30, 70, 20, 40, 60, 80)

    def test_folha(self):
        self.arv.remover(20, "j20")
        self.assertEqual(pontos(self.arv), [30, 40, 50, 60, 70, 80])
        self.assertIsNone(self.arv.raiz.esquerda.esquerda)

    def test_um_filho_esquerdo_e_direito(self):
        self.arv.remover(20, "j20")
        self.arv.remover(30, "j30")  # sobra só o filho direito (40)
        self.assertEqual(self.arv.raiz.esquerda.jogador.pontuacao, 40)
        arv = arvore_de(50, 30, 20)
        arv.remover(30, "j30")       # só filho esquerdo (20)
        self.assertEqual(arv.raiz.esquerda.jogador.pontuacao, 20)

    def test_dois_filhos_no_interno(self):
        self.arv.remover(30, "j30")  # substituído pelo sucessor (40)
        self.assertEqual(pontos(self.arv), [20, 40, 50, 60, 70, 80])
        self.assertEqual(self.arv.raiz.esquerda.jogador.pontuacao, 40)
        self.assertTrue(invariante_ok(self.arv))

    def test_dois_filhos_raiz(self):
        self.arv.remover(50, "j50")  # sucessor = 60
        self.assertEqual(self.arv.raiz.jogador.pontuacao, 60)
        self.assertEqual(pontos(self.arv), [20, 30, 40, 60, 70, 80])
        self.assertTrue(invariante_ok(self.arv))

    def test_sucessor_com_filho_direito(self):
        arv = arvore_de(50, 30, 80, 60, 70)  # sucessor de 50 é 60, que tem filho 70
        arv.remover(50, "j50")
        self.assertEqual(pontos(arv), [30, 60, 70, 80])
        self.assertTrue(invariante_ok(arv))

    def test_inexistente(self):
        self.assertIsNone(self.arv.remover(999, "x"))
        self.assertEqual(len(self.arv), 7)

    def test_esvaziar(self):
        for p in (50, 30, 70, 20, 40, 60, 80):
            self.assertIsNotNone(self.arv.remover(p, f"j{p}"))
        self.assertEqual(len(self.arv), 0)
        self.assertIsNone(self.arv.raiz)

    def test_aleatorio_contra_lista_ordenada(self):
        rnd = random.Random(1)
        arv, ref = ABB(), set()
        for _ in range(3000):
            p = rnd.randint(0, 300)
            chave = (p, f"n{p % 7}")
            if rnd.random() < 0.55:
                ok = arv.inserir(Jogador(chave[1], p))
                self.assertEqual(ok, chave not in ref)
                ref.add(chave)
            else:
                r = arv.remover(*chave)
                self.assertEqual(r is not None, chave in ref)
                ref.discard(chave)
        self.assertEqual([x.chave for x in arv.em_ordem()], sorted(ref))
        self.assertTrue(invariante_ok(arv))


class TestConsultas(unittest.TestCase):
    def setUp(self):
        self.arv = arvore_de(50, 30, 70, 20, 40, 60, 80)

    def test_min_max(self):
        self.assertEqual(self.arv.minimo().pontuacao, 20)
        self.assertEqual(self.arv.maximo().pontuacao, 80)
        self.assertIsNone(ABB().maximo())

    def test_top_n(self):
        self.assertEqual([x.pontuacao for x in self.arv.top_n(3)], [80, 70, 60])
        self.assertEqual(len(self.arv.top_n(100)), 7)
        self.assertEqual(self.arv.top_n(0), [])

    def test_intervalo(self):
        self.assertEqual([x.pontuacao for x in self.arv.intervalo(30, 60)], [30, 40, 50, 60])
        self.assertEqual(self.arv.intervalo(81, 99), [])
        self.assertEqual(len(self.arv.intervalo(0, 10**9)), 7)

    def test_intervalo_com_empates_na_borda(self):
        arv = ABB()
        for nick in ("a", "b", "c"):
            arv.inserir(Jogador(nick, 100))
        arv.inserir(Jogador("d", 99))
        arv.inserir(Jogador("e", 101))
        self.assertEqual(len(arv.intervalo(100, 100)), 3)

    def test_intervalo_aleatorio(self):
        rnd = random.Random(3)
        arv, todos = ABB(), []
        for i in range(500):
            jog = Jogador(f"p{i}", rnd.randint(0, 1000))
            arv.inserir(jog)
            todos.append(jog)
        for _ in range(50):
            lo = rnd.randint(0, 1000)
            hi = rnd.randint(lo, 1000)
            esperado = sorted(x.chave for x in todos if lo <= x.pontuacao <= hi)
            self.assertEqual([x.chave for x in arv.intervalo(lo, hi)], esperado)

    def test_predecessor_sucessor(self):
        self.assertEqual(self.arv.predecessor((50, "j50")).pontuacao, 40)
        self.assertEqual(self.arv.sucessor((50, "j50")).pontuacao, 60)
        self.assertIsNone(self.arv.predecessor((20, "j20")))
        self.assertIsNone(self.arv.sucessor((80, "j80")))
        self.assertEqual(self.arv.sucessor((55, "x")).pontuacao, 60)  # chave inexistente

    def test_altura(self):
        self.assertEqual(ABB().altura(), 0)
        self.assertEqual(self.arv.altura(), 3)
        degenerada = arvore_de(*range(3000))   # sem recursão: não estoura
        self.assertEqual(degenerada.altura(), 3000)


class TestRanking(unittest.TestCase):
    def montar(self, usar_hash):
        r = Ranking(usar_hash=usar_hash)
        for nick, p in (("ana", 500), ("bia", 900), ("caio", 1500), ("duda", 3200)):
            r.cadastrar(nick, p)
        return r

    def test_atualizar_reposiciona_na_arvore(self):
        for usar_hash in (True, False):
            r = self.montar(usar_hash)
            r.atualizar_pontuacao("ana", 2000)
            self.assertEqual([x.nickname for x in r.top_n(4)], ["duda", "ana", "caio", "bia"])
            self.assertTrue(invariante_ok(r.arvore))
            self.assertEqual(r.buscar("ana").pontuacao, 2000)

    def test_simular_partida(self):
        r = self.montar(True)
        r.simular_partida("ana", "bia")
        self.assertEqual(r.buscar("ana").pontuacao, 525)
        self.assertEqual(r.buscar("bia").pontuacao, 875)
        self.assertEqual((r.buscar("ana").vitorias, r.buscar("bia").derrotas), (1, 1))

    def test_pontuacao_nunca_negativa(self):
        r = self.montar(True)
        r.simular_partida("duda", "ana", pontos=10_000)
        self.assertEqual(r.buscar("ana").pontuacao, 0)

    def test_banir_e_duplicado(self):
        for usar_hash in (True, False):
            r = self.montar(usar_hash)
            self.assertFalse(r.cadastrar("ana", 10))
            self.assertTrue(r.remover("ana"))
            self.assertIsNone(r.buscar("ana"))
            self.assertFalse(r.remover("ana"))

    def test_matchmaking(self):
        r = self.montar(True)
        # ana(500) está a 400 de bia(900); caio(1500) está a 600 -> ana é mais próxima
        self.assertEqual(r.oponente_proximo("bia").nickname, "ana")
        self.assertEqual(r.oponente_proximo("duda").nickname, "caio")

    def test_ligas(self):
        self.assertEqual(calcular_elo(999), "Bronze")
        self.assertEqual(calcular_elo(1000), "Prata")
        self.assertEqual(calcular_elo(2999), "Ouro")
        self.assertEqual(calcular_elo(3000), "Diamante")
        r = self.montar(True)
        self.assertEqual([x.nickname for x in r.liga("prata")], ["caio"])


if __name__ == "__main__":
    unittest.main()
