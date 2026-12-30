import unittest
from analysis.zones import AberturaM1, Zona, martelo_invertido, martelo_verde, medir, sinal_call, sinal_put
from vision.candle_detector import Leitura


class TestZonas(unittest.TestCase):
    def setUp(self):
        self.candles = [Leitura((i*14, 50, 10, 35), 50 if i%2 else 79, 30, bool(i%2))
                        for i in range(29)]
        self.sinal = Leitura((406, 55, 10, 32), 83, 7, False)

    def test_martelo_e_localizacao(self):
        self.assertTrue(martelo_invertido(self.sinal))
        self.assertTrue(sinal_call(self.candles + [self.sinal]))
        self.assertFalse(sinal_call(self.candles[:-1] + [self.sinal]))
        self.assertFalse(sinal_call(self.candles + [Leitura((406, 70, 10, 32), 98, 7, False)]))
        self.assertFalse(martelo_invertido(self.sinal._replace(alta=True)))
        self.assertFalse(martelo_invertido(self.sinal._replace(altura_corpo=12)))

    def estrutura(self, alta):
        velas = self.candles.copy()
        extremos = [(40,84), (50,104), (30,84), (50,94)]
        if not alta:
            extremos = extremos[2:] + extremos[:2]
        for i, (y, base) in zip((5, 10, 15, 20), extremos):
            velas[i] = velas[i]._replace(caixa=(i*14, y, 10, base-y+1))
        return velas

    def test_entrada_unica(self):
        registro = AberturaM1()
        anteriores = [Leitura((-14, 50, 10, 35), 50, 30, True)] + self.estrutura(True)
        self.assertFalse(registro.atualizar((411, 83, 10), anteriores, 0))
        self.assertEqual(registro.atualizar((425, 81, 10), anteriores + [self.sinal], .4), "CALL")
        self.assertFalse(registro.atualizar((425, 75, 10), anteriores + [self.sinal], .6))

    def test_put_na_abertura_seguinte(self):
        sinal = Leitura((406, 47, 10, 32), 50, 7, True)
        self.assertTrue(sinal_put(self.candles + [sinal]))
        self.assertFalse(sinal_call(self.candles + [sinal]))
        registro = AberturaM1()
        anteriores = self.estrutura(False)
        self.assertFalse(registro.atualizar((411, 50, 10), anteriores, 0))
        self.assertEqual(registro.atualizar((425, 51, 10), anteriores + [sinal], .4), "PUT")
        self.assertFalse(registro.atualizar((425, 55, 10), anteriores + [sinal], .6))

    def test_bloqueia_contra_tendencia_e_sem_estrutura(self):
        put = Leitura((406, 47, 10, 32), 50, 7, True)
        for antes, vela, motivo in [(self.estrutura(False), self.sinal, "baixa"),
                                     (self.estrutura(True), put, "alta"),
                                     (self.candles, self.sinal, "sem sequência")]:
            with self.subTest(motivo=motivo):
                m = AberturaM1()
                m.atualizar((411, 50, 10), antes, 0)
                self.assertFalse(m.atualizar((425, 51, 10), antes + [vela], .4))
                self.assertIn(motivo, m.bloqueio)
                self.assertEqual(m.confirmados, 1)

    def test_put_rejeita_padrao_ou_regiao_incorretos(self):
        sinal = Leitura((406, 47, 10, 32), 50, 7, True)
        self.assertFalse(martelo_verde(sinal._replace(alta=False)))
        self.assertFalse(martelo_verde(sinal._replace(altura_corpo=12)))
        self.assertFalse(martelo_verde(sinal._replace(fechamento=55)))
        self.assertFalse(sinal_put(self.candles + [Leitura((406, 68, 10, 32), 71, 7, True)]))
        self.assertFalse(sinal_put(self.candles[:-1] + [sinal]))

    def test_retorno_e_rompimento(self):
        z = Zona(False, 0, 0, 79, 84, [], [])
        candles = [self.candles[0], self.candles[2], Leitura((42, 40, 10, 20), 40, 20, True),
                   self.candles[4], Leitura((70, 65, 10, 40), 95, 30, False)]
        medir(z, candles, 10)
        self.assertEqual(z.reacoes, [39, 0])
        self.assertEqual(z.contatos, [5, 61])
        self.assertTrue(z.pendente)
        self.assertFalse(z.rompida)
        for proximo, esperado in [(self.candles[0], False), (candles[-1], True)]:
            zona = Zona(False, 0, 0, 79, 84, [], [])
            medir(zona, candles + [proximo._replace(caixa=(84, *proximo.caixa[1:]))], 10)
            self.assertEqual(zona.rompida, esperado)
            self.assertFalse(zona.pendente)
