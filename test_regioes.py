from datetime import datetime
import unittest

from analysis.zones import Zona, extremos_m15, selecionar_zonas, zonas
from models.candle import Candle


def vela(i, y):
    return Candle((14*i, y, 10, 20), y, 20, True)


class TestRegioes(unittest.TestCase):
    def setUp(self):
        self.velas = [vela(i, 80) for i in range(35)]

    def test_reacao_supera_quantidade_e_remove_vizinhas(self):
        fraca = Zona(False, 0, 400, 100, 102, list(range(6)), [2, 4])
        forte = Zona(False, 0, 400, 105, 108, [5, 50, 95], [40, 50])
        self.assertEqual(selecionar_zonas([fraca, forte], self.velas, None), [forte])

    def test_limite_e_espacamento(self):
        candidatas = [Zona(y < 80, 0, 400, y, y+2, [5, 50, 95], [30])
                      for y in (10, 40, 60, 100, 130, 150)]
        resultado = selecionar_zonas(candidatas, self.velas, None)
        self.assertEqual(len(resultado), 3)
        self.assertEqual(len({z.resistencia for z in resultado}), 2)

    def test_quarto_fechado_e_lacuna(self):
        ref = datetime(2026, 1, 1, 9, 7), 35*14 + 5
        self.velas[12] = vela(12, 1)
        self.velas[13] = vela(13, 40)
        self.velas[27] = vela(27, 120)
        self.velas[28] = vela(28, 150)
        self.assertEqual(extremos_m15(self.velas, ref), (40, 139))
        del self.velas[31]
        self.assertEqual(extremos_m15(self.velas, ref), (40, 139))
        del self.velas[20]
        self.assertFalse(extremos_m15(self.velas, ref))

    def test_inversao_pede_novos_toques(self):
        for n in (2, 3):
            velas = [vela(i, 100) for i in range(15)]
            for i in range(15, 35):
                toque = vela(i, 70)._replace(caixa=(14*i, 70, 10, 31))
                velas.append(toque if i in (18, 23, 28)[:n] else vela(i, 55))
            inversoes = [z for z in zonas(velas) if z.invertida and not z.resistencia]
            self.assertEqual(bool(inversoes), n == 3)
