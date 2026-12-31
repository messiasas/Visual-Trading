import unittest

import numpy as np

from vision.candle_detector import detectar_candles


class TestDetector(unittest.TestCase):
    def setUp(self):
        self.imagem = np.zeros((240, 640, 4), dtype=np.uint8)

    def test_sequencia_com_cores_alternadas(self):
        esperadas = []
        for i in range(16):
            x, y = 20 + 18 * i, 160 - 7 * i
            cor = (70, 190, 20, 255) if i % 2 else (80, 50, 235, 255)
            self.imagem[y:y+22, x:x+12] = cor
            if i != 6:
                self.imagem[y-6:y+30, x+5:x+7] = cor
                esperadas.append((x, y-6, 12, 36))
            else:
                esperadas.append((x, y, 12, 22))
        self.imagem[10:40, 500:570] = (0, 255, 0, 255)
        self.assertEqual(detectar_candles(self.imagem), esperadas)

    def test_borda_e_botoes(self):
        self.imagem[:, :4] = (177, 226, 69, 255)
        for x in range(20, 600, 90):
            self.imagem[80:110, x:x+70] = (0, 0, 255, 255)
        self.assertEqual(detectar_candles(self.imagem), [])

    def test_pavio_dessaturado_contiguo_sem_estender_ate_ruido(self):
        for x in (20, 38, 56):
            self.imagem[90:110, x:x+12] = (60, 180, 55, 255)
            self.imagem[90:120, x+5] = (60, 180, 55, 255)
        self.imagem[66:90, 43] = (130, 149, 135, 255)
        self.imagem[45:65, 43] = (130, 149, 135, 255)
        self.assertIn((38, 66, 12, 54), detectar_candles(self.imagem))

    def test_recupera_corpo_irregular_sem_inventar_coluna_ausente(self):
        for i in range(20):
            if i == 14:
                continue
            x = 20 + 18*i
            self.imagem[90:110, x:x+12] = (60, 180, 55, 255)
            self.imagem[82:120, x+5:x+7] = (60, 180, 55, 255)
            if i == 6:
                self.imagem[92:108, x:x+3] = 0
        caixas = detectar_candles(self.imagem)
        self.assertEqual([c[0] for c in caixas], [20+18*i for i in range(20) if i != 14])


if __name__ == "__main__":
    unittest.main()
