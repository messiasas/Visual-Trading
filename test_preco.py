import unittest

import numpy as np

from vision.preco import MODELOS, ler_preco


class TestPreco(unittest.TestCase):
    area = (76, 0, 169, 100)

    def etiqueta(self, texto):
        frame = np.zeros((100, 220, 4), np.uint8)
        frame[34:66, 110:200, :3] = (10, 80, 180)
        x = 124
        for i, numero in enumerate(texto):
            if numero == '.':
                frame[54, x, :3] = 255
                x += 3
                continue
            h = 9 if i < 5 else 12
            glifo = next(m for n, m in MODELOS if n == numero and len(m) == h)
            w = glifo.shape[1]
            frame[55-h:55, x:x+w, :3][glifo > 0] = 240
            x += w + 1
        return frame

    def test_valor_e_zeros(self):
        for texto in ('0.150961', '0.145000'):
            frame = self.etiqueta(texto)
            self.assertEqual(ler_preco(frame, self.area), texto)
            self.assertEqual(ler_preco(frame[:, :, :3], self.area), texto)

    def test_sem_reaproveitar_valor(self):
        frame = self.etiqueta('0.150961')
        self.assertEqual(ler_preco(frame, self.area), '0.150961')
        self.assertIsNone(ler_preco(frame, None))
        frame[54, 131, :3] = (10, 80, 180)
        self.assertIsNone(ler_preco(frame, self.area))
        frame[:] = 0
        self.assertIsNone(ler_preco(frame, self.area))

    def test_formato_incompleto(self):
        self.assertIsNone(ler_preco(self.etiqueta('0.15096'), self.area))
