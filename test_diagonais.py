import unittest
from dataclasses import replace

from analysis.linhas import Linha, acompanhar_diagonais, estado_diagonal, identificar_linhas
from analysis.regiao import MarcacoesM1, selecionar_regiao
from models.candle import Candle


def vela(i, abertura, fechamento, pavio=4):
    corpo = abs(abertura-fechamento)+1
    return Candle((10*i, min(abertura, fechamento)-pavio, 8, corpo+2*pavio),
                  fechamento, corpo, fechamento < abertura)


class TestDiagonais(unittest.TestCase):
    def test_corpos_intermediarios_impedem_reta_amarela(self):
        # Recorte normalizado do mesmo movimento. O par central compartilha
        # a borda de corpo. A reta curta cortaria ambos em mais de 20 px.
        for lado in (1, -1):
            v = []
            for i in range(53):
                base = 530 - 6*i - 95
                base = {4: 525, 5: 525, 15: 408, 28: 371, 29: 371,
                        42: 281, 43: 280}.get(i, base)
                y = base if lado == 1 else 700-base
                v.append(vela(i, y, y-40*lado, 18))
            tipo = "LTA" if lado == 1 else "LTB"
            for janela in (v, v[10:]):
                for linha in identificar_linhas(janela) + acompanhar_diagonais(janela)[0]:
                    if linha.tipo == tipo:
                        self.assertNotEqual(linha.contatos[0][0], 154)
                        for i in (28, 29):
                            borda = v[i].base_corpo if lado == 1 else v[i].topo_corpo
                            self.assertLessEqual(abs(linha.y(i*10+4)-borda), 5)
            self.assertTrue(any(l.tipo == tipo and l.contatos[0][0] == 54
                                for l in acompanhar_diagonais(v)[0]))

    def test_apoios_distantes_e_dois_cortes_print_5(self):
        # Intervalos de 40 e 26 colunas, primeiro apoio fora das últimas 60.
        v = []
        for i in range(78):
            base = 500-2*i - (0 if i in (3, 43, 69) else 60)
            v.append(vela(i, base, base-30))
        v.append(vela(78, 310, 340, 20))
        ativas, _ = acompanhar_diagonais(v)
        linha = next(l for l in ativas if l.tipo == "LTA")
        self.assertEqual(linha.y(784), 344)
        v.append(vela(79, 311, 357))
        ativas, rompidas = acompanhar_diagonais(v)
        self.assertFalse(any(l.tipo == "LTA" for l in ativas))
        self.assertIn(replace(linha, rompida=True), rompidas)
        v.append(vela(80, 357, 326))
        for i in range(81, 90):
            v.append(vela(i, 500-2*i-2, 500-2*i-20, 18))
            ativas, rompidas = acompanhar_diagonais(v)
            self.assertFalse(any(l.tipo == "LTA" and abs(l.y(784)-344) < 10
                                 for l in ativas+rompidas))

    def test_reteste_e_cortes_separados_nos_dois_sentidos(self):
        for tipo, lado in (("LTA", 1), ("LTB", -1)):
            l = Linha(tipo, ((4, 300), (104, 300-10*lado), (204, 300-20*lado)))
            def par(i, a, f):
                return vela(i, 300+lado*(a-i), 300+lado*(f-i))
            v = [par(i, -25, -15) for i in range(30)]
            v.append(par(30, -15, 18))
            rompida = replace(l, rompida=True)
            def buscar(preco):
                return selecionar_regiao(v, "BAIXA" if lado == 1 else "ALTA",
                                          [], (rompida,), [], 334, preco, chaves=())
            self.assertIsNone(buscar(l.y(334)+lado*18))
            v.extend([par(31, 18, 30), par(32, 30, -2)])
            self.assertEqual(estado_diagonal(l, v, 5), 1)
            r = buscar(l.y(334))
            self.assertEqual((r.tipo, r.piso_rrc, r.origem_diagonal), ("RRC", lado < 0, tipo))
            memoria = MarcacoesM1(v, 334, (), [], [], retornos=(rompida,))
            linhas, _, regiao = memoria.projetar((5, 2, 10), (339, 2*l.y(334)+10), "LATERAL")
            self.assertEqual(linhas[0].y(339), regiao.y)
            v.extend([par(33, -2, 20), par(34, 20, -20)])
            self.assertEqual(estado_diagonal(l, v, 5), 2)
