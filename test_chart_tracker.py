import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from vision.candle_detector import Leitura, remover_sobreposicoes
from vision.chart_tracker import RastreadorM1
from vision.escala import Escala
from analysis.zones import AberturaM1


class TestVirada(unittest.TestCase):
    def setUp(self):
        self.candles = [Leitura((i*14, 50, 10, 20), 50 if i%2 else 69, 20, bool(i%2))
                        for i in range(30)]
        self.novo = Leitura((420, 36, 10, 35), 65, 7, False)
        self.m = AberturaM1()
        self.m.atualizar((425, 65, 10), self.candles, 0)

    def test_contornos_na_mesma_coluna(self):
        marcador = Leitura((30, 65, 6, 5), 65, 5, True)
        velas = self.candles[:3]
        self.assertEqual(remover_sobreposicoes(velas + [marcador]), velas)

    def test_repeticao_apos_intervalo_de_seguranca(self):
        m = AberturaM1()
        hora = datetime(2026, 12, 29, 10, 1)
        fechados = self.candles + [self.novo]
        m.atualizar((425, 65, 10), self.candles, 0, hora - timedelta(seconds=1))
        m.atualizar((439, 65, 10), fechados, .4, hora)
        primeiro = m.ultimo_fechado
        with patch("analysis.zones.sinal_call", return_value=True) as call:
            for t, data in [(56, hora), (57, hora - timedelta(minutes=1))]:
                m.atualizar((425, 65, 10), self.candles, t, data)
                self.assertFalse(m.atualizar((439, 65, 10), fechados, t+.4, data))
            call.assert_not_called()
        self.assertEqual(m.total, 1)
        self.assertEqual(list(m.historico.values()), [primeiro])

    def test_deslocamento_horizontal(self):
        movidos = [c._replace(caixa=(c.caixa[0]+14, 50, 10, 20)) for c in self.candles]
        self.m.atualizar((439, 65, 10), movidos, .4)
        self.assertEqual(self.m.total, 0)

    def test_arraste_com_velas_iguais_e_retomada(self):
        m = AberturaM1()
        antes = [c._replace(alta=True, fechamento=50) for c in self.candles]
        depois = [c._replace(caixa=(c.caixa[0]+14, 110, 10, 40), fechamento=110)
                  for c in antes]
        m.atualizar((425, 65, 10), antes, 0)
        original = m.id_atual
        m.atualizar((439, 140, 10), depois, .4)
        self.assertEqual(m.id_atual, original)
        self.assertFalse(m.historico)
        m.atualizar((453, 140, 10), depois + [self.novo._replace(caixa=(434, 36, 10, 35))], .8)
        self.assertEqual(list(m.historico), [original])

    def test_zoom_com_largura_arredondada_igual(self):
        ampliados = [c._replace(caixa=(i*16, 50, 10, 20)) for i, c in enumerate(self.candles)]
        self.m.atualizar((439, 65, 10), ampliados, .4)
        self.assertEqual(self.m.total, 0)

    def test_escala_vertical_e_virada(self):
        maiores = [Leitura((c.caixa[0], 110, 10, 40), c.fechamento*2+10, 40, c.alta)
                   for c in self.candles]
        self.m.atualizar((439, 130, 10), maiores + [self.novo], .4)
        self.assertEqual((self.m.total, self.m.confirmados), (1, 1))

    def test_perda_e_recuperacao_sem_sinal(self):
        self.m.atualizar((439, 65, 10), self.candles, .4)
        self.assertEqual((self.m.total, self.m.confirmados), (1, 0))
        with patch("analysis.zones.sinal_call", return_value=True) as call:
            for t in (.6, .8):
                self.assertFalse(self.m.atualizar((439, 65, 10), self.candles + [self.novo], t))
            call.assert_not_called()
        self.assertEqual((self.m.total, self.m.confirmados), (1, 1))
        self.assertEqual(list(self.m.historico.values()), [self.m.ultimo_fechado])
        self.assertEqual(self.m.ultimo_fechado.medidas.altura_relativa, 1.75)

    def test_ohlc_recuperado_usa_quadro_da_recuperacao(self):
        self.m.atualizar((439, 65, 10), self.candles, .4, escala=Escala(200, 1))
        self.assertFalse(self.m.historico)
        retorno = self.m.atualizar((439, 65, 10), self.candles + [self.novo], .6,
                                   escala=Escala(100, 1))
        self.assertFalse(retorno)
        self.assertEqual(self.m.ultimo_fechado.ohlc, (41, 64, 30, 35))

    def test_ohlc_fica_fixado_na_virada(self):
        fechados = self.candles + [self.novo]
        self.m.atualizar((439, 65, 10), fechados, .4, escala=Escala(100, 1))
        self.m.atualizar((439, 65, 10), fechados, .8, escala=Escala(200, 1))
        self.assertEqual(self.m.ultimo_fechado.ohlc, (41, 64, 30, 35))
        self.assertIsNone(self.novo.ohlc)

    def test_sem_escala_mantem_registro_sem_inventar_precos(self):
        fechados = self.candles + [self.novo]
        self.m.atualizar((439, 65, 10), fechados, .4)
        self.m.atualizar((439, 65, 10), fechados, .8, escala=Escala(100, 1))
        self.assertEqual(self.m.confirmados, 1)
        self.assertIsNone(self.m.ultimo_fechado.ohlc)

    def test_grafico_ruim_registra_fechamento_sem_avaliar_sinal(self):
        with patch("analysis.zones.sinal_call") as call, patch("analysis.zones.sinal_put") as put:
            self.assertFalse(self.m.atualizar((439, 65, 10), self.candles + [self.novo],
                                              .4, avaliar_sinal=False))
            self.assertEqual(self.m.confirmados, 1)
            call.assert_not_called()
            put.assert_not_called()

    def test_historico_por_sessao(self):
        self.assertFalse(self.m.historico)
        fechados = self.candles + [self.novo]
        self.m.atualizar((439, 65, 10), fechados, .4)
        primeiro = self.m.ultimo_fechado
        self.assertEqual(primeiro.medidas.altura_relativa, 1.75)
        for t in (1, 2, 59.9):
            self.m.atualizar((439, 60, 10), fechados, t)
        self.assertEqual(self.m.confirmados, 1)
        fechados.append(self.novo._replace(caixa=(434, 36, 10, 35)))
        self.m.atualizar((453, 60, 10), fechados, 60.4)
        self.assertEqual(list(self.m.historico.values()), [primeiro, self.m.ultimo_fechado])
        self.assertEqual(self.m.confirmados, 2)
        self.assertFalse(AberturaM1().historico)

    def test_zoom_ou_interrupcao(self):
        for w, t in [(20, .4), (10, 5)]:
            m = AberturaM1()
            m.atualizar((425, 65, 10), self.candles, 0)
            m.atualizar((439, 65, w), self.candles + [self.novo], t)
            self.assertEqual(m.total, 0)


class TestRastreador(unittest.TestCase):
    def setUp(self):
        self.rastreador = RastreadorM1()
        self.area = (94, 94, 1720, 920)
        self.leituras = [Leitura((i * 14, 50, 10, 20), 50, 20, True) for i in range(40)]

    @patch("vision.chart_tracker.localizar_preco")
    def test_amostra_intermediaria_confirma_apenas_a_nova_coluna(self, localizar):
        for previo in (100, 113):
            rastreador = RastreadorM1()
            localizar.side_effect = [(100, 90), (114, 84), (previo, 86)]
            rastreador.atualizar(None, self.area, self.leituras)
            atual = rastreador.atualizar(None, self.area, self.leituras, amostra=object())
            self.assertEqual(atual, (114, 84, 10) if previo == 113 else None)

    @patch("vision.chart_tracker.localizar_preco")
    def test_movimento_perda_e_retomada(self, localizar):
        localizar.side_effect = [(100, 90), (101, 84), None, (99, 80), (98, 80),
                                 (120, 80), (120, 78)]
        resultados = [self.rastreador.atualizar(None, self.area, self.leituras) for _ in range(7)]
        self.assertEqual(resultados, [None, (101, 84, 10), None, None, (98, 80, 10),
                                      None, (120, 78, 10)])
        self.assertIsNone(self.rastreador.atualizar(None, None, self.leituras))
        self.assertIsNone(self.rastreador.anterior)

    @patch("vision.chart_tracker.localizar_preco", return_value=(100, 100))
    def test_mudanca_de_zoom(self, localizar):
        self.rastreador.atualizar(None, self.area, self.leituras)
        maiores = [c._replace(caixa=(0, 0, 24, 60)) for c in self.leituras]
        self.assertIsNone(self.rastreador.atualizar(None, self.area, maiores))
        self.assertEqual(self.rastreador.atualizar(None, self.area, maiores), (100, 100, 24))
