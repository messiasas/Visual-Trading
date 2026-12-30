import unittest

import numpy as np

from models.candle import Candle
from vision.candle_detector import ler_candles


class TestCandle(unittest.TestCase):
    def test_normalizacao_com_zoom_e_deslocamento(self):
        for alta in (True, False):
            original = Candle((10, 100, 8, 50), 115 if alta else 144, 30, alta)
            ampliada = Candle((60, 300, 16, 100), 330 if alta else 389, 60, alta)
            m = original.normalizar([Candle((0, 0, 8, 25), 0, 25, True)]).medidas
            self.assertEqual(m, ampliada.normalizar([original]).medidas)
            self.assertEqual(m.altura_relativa, 2)
            self.assertEqual((m.abertura, m.fechamento), (.1, .7) if alta else (.7, .1))
            self.assertAlmostEqual(m.corpo + m.pavio_superior + m.pavio_inferior, 1)

    def test_referencia_recente_e_ausente(self):
        c = Candle((10, 50, 5, 1), 50, 1, False)
        grande = Candle((20, 50, 5, 90), 50, 90, True)
        self.assertIsNone(c.normalizar([]).medidas.altura_relativa)
        anteriores = [grande] * 30 + [c] * 19 + [grande]
        self.assertEqual(c.normalizar(anteriores).medidas.altura_relativa, 1)

    def test_geometria_nas_duas_direcoes(self):
        for alta, abertura, fechamento in [(True, 144, 115), (False, 115, 144)]:
            c = Candle((10, 100, 8, 50), fechamento, 30, alta)
            self.assertEqual((c.maxima, c.minima, c.abertura), (100, 149, abertura))
            self.assertEqual((c.pavio_superior, c.pavio_inferior), (15, 5))
            self.assertEqual(c.proporcao_corpo, .6)
            self.assertEqual(c.proporcao_pavio_superior, .3)
            self.assertEqual(c.proporcao_pavio_inferior, .1)

    def test_um_pixel_sem_pavios(self):
        c = Candle((10, 50, 5, 1), 50, 1, False)
        self.assertEqual(c.abertura, c.fechamento)
        self.assertEqual((c.pavio_superior, c.pavio_inferior), (0, 0))
        self.assertEqual(c.proporcao_corpo, 1)

    def test_integracao_detector(self):
        imagem = np.zeros((100, 80, 3), dtype=np.uint8)
        for x in (10, 25, 40):
            imagem[20:70, x+4:x+6, 1] = 255
            imagem[35:65, x:x+10, 1] = 255
        candles = ler_candles(imagem)
        self.assertEqual(len(candles), 3)
        for c in candles:
            self.assertIsInstance(c, Candle)
            self.assertEqual((c.abertura, c.fechamento), (64, 35))
            self.assertAlmostEqual(c.proporcao_corpo + c.proporcao_pavio_superior
                                   + c.proporcao_pavio_inferior, 1)
