from datetime import datetime
import unittest

from analysis.zones import Zona, extremos_m15, reconstruir_m15, selecionar_zonas, zonas
from vision.escala import Escala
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

    def test_m15_ohlc_do_quarto_anterior(self):
        ref = datetime(2026, 1, 1, 9, 7, 25), 35*14 + 5
        self.velas[12] = vela(12, 1)
        self.velas[13] = vela(13, 60)
        self.velas[18] = vela(18, 30)
        self.velas[20] = vela(20, 110)
        self.velas[27] = Candle((14*27, 75, 10, 20), 90, 8, False)
        self.velas[28] = vela(28, 150)
        q = reconstruir_m15(self.velas, ref, Escala(200, 1))
        self.assertEqual(q.inicio, datetime(2026, 1, 1, 8, 45))
        self.assertEqual(q.fim, datetime(2026, 1, 1, 9))
        self.assertEqual(q.ohlc, (121, 170, 71, 110))

    def test_m15_meia_noite_e_virada_visual(self):
        eixo = Escala(200, 1)
        for segundo in (0, 1, 2):
            ref = datetime(2026, 1, 1, 0, 0, segundo), 35*14 + 5
            q = reconstruir_m15(self.velas, ref, eixo)
            if segundo < 2:
                self.assertIsNone(q)
            else:
                self.assertEqual(q.inicio, datetime(2025, 12, 31, 23, 45))
                self.assertEqual(q.fim, datetime(2026, 1, 1))

    def test_m15_recusa_falha_nas_pontas_duplicata_e_recorte(self):
        ref = datetime(2026, 1, 1, 9, 7, 25), 35*14 + 5
        eixo = Escala(200, 1)
        for i in (13, 20, 27):
            self.assertIsNone(reconstruir_m15(self.velas[:i]+self.velas[i+1:], ref, eixo))
            self.assertIsNone(reconstruir_m15(self.velas[:i+1]+self.velas[i:], ref, eixo))
        self.assertIsNone(reconstruir_m15(self.velas, ref, None))
        self.assertIsNone(reconstruir_m15(self.velas, None, eixo))
        self.assertIsNone(reconstruir_m15(self.velas, ref, Escala(200, 1, (80, 150))))

    def test_inversao_pede_novos_toques(self):
        for n in (2, 3):
            velas = [vela(i, 100) for i in range(15)]
            for i in range(15, 35):
                toque = vela(i, 70)._replace(caixa=(14*i, 70, 10, 31))
                velas.append(toque if i in (18, 23, 28)[:n] else vela(i, 55))
            inversoes = [z for z in zonas(velas) if z.invertida and not z.resistencia]
            self.assertEqual(bool(inversoes), n == 3)
