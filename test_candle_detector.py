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


if __name__ == "__main__":
    unittest.main()
