import unittest
from datetime import datetime, timedelta, timezone

from analysis.zones import AberturaM1
from models.candle import Candle


class TestIdentificacao(unittest.TestCase):
    def setUp(self):
        self.m = AberturaM1()
        self.ativo = (425, 50, 10)
        self.candles = [Candle((i*14, 40, 10, 30), 50, 10, True) for i in range(31)]

    def ids(self, candles, ativo):
        itens = self.m.ids.atribuir(candles, ativo, self.m.total)
        return [c.identificador for c in itens]

    def test_cor_deslocamento_zoom_e_lacuna(self):
        ids = self.ids(self.candles, self.ativo)
        self.assertEqual(len(set(ids)), 31)
        self.assertEqual(ids[-1], self.m.id_atual)
        movidos = [Candle((2*c.caixa[0]+50, 40, 20, 32), 61, 12, False)
                   for c in self.candles]
        del movidos[15]
        self.assertEqual(self.ids(movidos, (900, 61, 20)), ids[:15] + ids[16:])

    def test_virada_e_recuperacao(self):
        original = self.m.id_atual
        self.m.atualizar(self.ativo, self.candles[:-1], 0)
        novo = (439, 51, 10)
        self.m.atualizar(novo, self.candles[:-1], .4)
        self.assertNotEqual(self.m.id_atual, original)
        self.m.atualizar(novo, self.candles, .6)
        self.assertEqual(self.m.ultimo_fechado.identificador, original)
        self.assertEqual(self.ids(self.candles, novo)[-1], original)
        self.assertNotEqual(AberturaM1().id_atual, original)

    def test_marcador_sobre_candle(self):
        marcador = Candle((422, 48, 6, 4), 48, 4, True)
        ids = self.ids(self.candles + [marcador], self.ativo)
        self.assertEqual(ids[-2:], [self.m.id_atual, None])

    def test_horarios_m1_e_recuperacao_na_meia_noite(self):
        fuso = timezone(timedelta(hours=-3))
        inicio = datetime(2026, 12, 31, 23, 59, tzinfo=fuso)
        fim = inicio + timedelta(minutes=1)
        self.m.atualizar(self.ativo, self.candles[:-1], 0, inicio + timedelta(seconds=35))
        itens = self.m.ids.atribuir(self.candles, self.ativo, 0)
        self.assertEqual(itens[-1].horario_abertura, inicio)
        self.assertIsNone(itens[-1].horario_fechamento)
        self.assertEqual(itens[-2].horario_fechamento, inicio)
        self.assertEqual(itens[-2].horario_abertura, inicio - timedelta(minutes=1))
        self.m.atualizar(self.ativo, self.candles[:-1], 25, fim)
        self.assertIsNone(self.m.ultimo_fechado)
        novo = (439, 51, 10)
        self.m.atualizar(novo, self.candles[:-1], 25.4, fim + timedelta(milliseconds=400))
        self.m.atualizar(novo, self.candles, 26, fim + timedelta(seconds=1))
        fechado = self.m.ultimo_fechado
        self.assertEqual(fechado.identificador, itens[-1].identificador)
        self.assertEqual((fechado.horario_abertura, fechado.horario_fechamento), (inicio, fim))
        self.assertEqual(self.m.ids.abertura_atual, fim)
