import unittest
from unittest.mock import patch

from vision.candle_detector import Leitura
from vision.chart_tracker import RastreadorM1


class TestRastreador(unittest.TestCase):
    def setUp(self):
        self.rastreador = RastreadorM1()
        self.area = (94, 94, 1720, 920)
        self.leituras = [Leitura((i * 14, 50, 10, 20), 50, 20, True) for i in range(40)]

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
