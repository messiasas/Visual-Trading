import unittest

from analysis.pivos import identificar_pivos, Pivo, tendencia_m1
from models.candle import Candle


def vela(i, topo=50, fundo=90):
    return Candle((14*i, topo, 10, fundo-topo+1), 60, 10, True)


class TestPivos(unittest.TestCase):
    def setUp(self):
        self.velas = [vela(i) for i in range(32)]

    def test_pavios_e_ordem(self):
        v = self.velas
        v[5] = vela(5, fundo=110)
        v[12] = vela(12, topo=30)
        pontos = identificar_pivos(v)
        self.assertEqual(pontos, [Pivo(v[5], False), Pivo(v[12], True)])
        self.assertEqual([p.y for p in pontos], [110, 30])

    def test_patamar_e_confirmacao(self):
        v = self.velas
        v[28], v[29] = vela(28, 20), vela(29, 20)
        self.assertEqual(identificar_pivos(v[:-1]), [])
        self.assertEqual(identificar_pivos(v), [Pivo(v[29], True)])

    def test_minimo_e_lacuna(self):
        v = self.velas
        v[10] = vela(10, 25)
        self.assertFalse(identificar_pivos(v[:29]))
        self.assertEqual(identificar_pivos(v[:30]), [Pivo(v[10], True)])
        del v[11]
        self.assertFalse(identificar_pivos(v))

    def test_sem_extremos_nas_bordas(self):
        v = self.velas
        v[1], v[-2] = vela(1, 10), vela(30, fundo=120)
        self.assertFalse(identificar_pivos(v))

    def test_contexto_lateral_misto_e_rompido(self):
        v = self.velas
        v[6], v[11] = vela(6, 40), vela(11, fundo=110)
        v[17], v[23] = vela(17, 39), vela(23, fundo=111)
        self.assertEqual(tendencia_m1(v, identificar_pivos(v)), "lateral")
        v[17] = vela(17, 25)
        self.assertEqual(tendencia_m1(v, identificar_pivos(v)), "estrutura indefinida")
        v[23] = vela(23, fundo=100)
        self.assertEqual(tendencia_m1(v, identificar_pivos(v)), "alta")
        v[-1] = vela(31, 55, 125)._replace(fechamento=106)
        self.assertEqual(tendencia_m1(v, identificar_pivos(v)), "fundo rompido")

    def test_expira_estrutura_antiga(self):
        v = self.velas
        v[6], v[11] = vela(6, 40), vela(11, fundo=110)
        v[17], v[21] = vela(17, 25), vela(21, fundo=100)
        self.assertEqual(tendencia_m1(v, identificar_pivos(v)), "alta")
        v.append(vela(32))
        self.assertEqual(tendencia_m1(v, identificar_pivos(v)), "sem pivô recente")
