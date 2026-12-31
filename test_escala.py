import unittest

import numpy as np

from models.candle import Candle
from vision.escala import Escala, ajustar, calibrar
from vision.preco import MODELOS


class TestEscala(unittest.TestCase):
    def test_ohlc_por_direcao_e_pavios(self):
        eixo = Escala(100, .5)
        caixa = (0, 10, 8, 21)
        self.assertEqual(eixo.ohlc(Candle(caixa, 14, 11, True)), (88, 95, 85, 93))
        self.assertEqual(eixo.ohlc(Candle(caixa, 24, 11, False)), (93, 95, 85, 88))
        self.assertEqual(eixo.ohlc(Candle(caixa, 20, 1, True)), (90, 95, 85, 90))

    def test_ohlc_recusa_pavio_cortado_ou_corpo_fora_da_vela(self):
        eixo = Escala(100, .5, (10, 40))
        self.assertIsNone(eixo.ohlc(Candle((0, 10, 8, 20), 15, 5, True)))
        self.assertIsNone(eixo.ohlc(Candle((0, 20, 8, 20), 24, 5, False)))
        self.assertIsNone(eixo.ohlc(Candle((0, 20, 8, 10), 28, 5, True)))

    def test_ignora_leitura_isolada(self):
        eixo = ajustar([(10, .18), (110, .17), (210, .16), (310, .18)])
        self.assertAlmostEqual(eixo.preco(60), .175)
        self.assertAlmostEqual(eixo.por_pixel, .0001)

    def test_rejeita_insuficiente_invertida_ou_incoerente(self):
        self.assertIsNone(ajustar([(10, .18), (110, .17)]))
        self.assertIsNone(ajustar([(10, .16), (110, .17), (210, .18)]))
        self.assertIsNone(ajustar([(10, .18), (110, .17), (210, .14)]))

    def test_grade_e_conferencia_da_etiqueta(self):
        area = (76, 0, 300, 350)
        for intervalo in (80, 100):
            frame = np.zeros((350, 340, 4), np.uint8)
            for i, valor in enumerate(('0.18', '0.17', '0.16')):
                y = 40 + i * intervalo
                frame[y, 120:300, :3] = 60
                x = 303
                for c in valor:
                    if c == '.':
                        frame[y+4, x, :3] = 60
                        x += 3
                    else:
                        m = next(m for n, m in MODELOS if n == c and len(m) == 9)
                        frame[y-4:y+5, x:x+m.shape[1], :3][m > 0] = 60
                        x += m.shape[1]+2
            meio = 40 + intervalo//2
            frame[meio, 120:300, :3] = (10, 80, 180)
            eixo = calibrar(frame, area, '0.175000')
            self.assertAlmostEqual(eixo.preco(meio), .175)
            self.assertAlmostEqual(eixo.por_pixel, .01/intervalo)
            self.assertIsNone(calibrar(frame, area, '0.172000'))
            frame[:] = 0
            self.assertIsNone(calibrar(frame, area))
