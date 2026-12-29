import unittest
import numpy as np

from analysis.support_resistance import Faixa, identificar_faixas, toques
from vision.candle_detector import Leitura, ler_candles


def exemplo(total, lateral):
    candles = []
    for i in range(total):
        y = 50 + (i % 2) * 34 if i < lateral else 130 + i * 9
        alta = i % 2 == 0
        candles.append(Leitura((i * 12, y if alta else y - 19, 8, 20), y, 20, alta))
    return candles


class TestFaixas(unittest.TestCase):
    def test_dois_candles_entre_confirmacoes(self):
        for indices, esperado in [((0, 1, 2), False), ((0, 2, 4), False),
                                  ((0, 3, 6), True), ((0, 1, 3, 4, 6), True),
                                  ((0, 13, 26), True)]:
            with self.subTest(indices=indices):
                candles = [Leitura((i*12, 60, 8, 20), 79, 20, False) for i in range(31)]
                for i in indices:
                    candles[i] = Leitura((i*12, 40, 8, 40), 79, 20, False)
                linhas = [f for f in identificar_faixas(candles) if f.resistencia == 40]
                self.assertEqual(bool(linhas), esperado)
                if esperado:
                    pontos = [4, 160, 316] if indices[-1] == 26 else [4, 40, 76]
                    self.assertEqual(toques(candles, linhas[0], True), pontos)

    def test_quase_toque_nao_confirma(self):
        candles = [Leitura((i * 12, 60, 8, 20), 79, 20, False) for i in range(31)]
        for i, y in [(0, 40), (5, 40), (10, 41)]:
            candles[i] = Leitura((i * 12, y, 8, 80-y), 79, 20, False)
        self.assertFalse(any(f.resistencia == 40 for f in identificar_faixas(candles)))
        faixa = next(f for f in identificar_faixas(candles) if f.resistencia == 41)
        self.assertEqual(toques(candles, faixa, True), [4, 64, 124])

    def test_pavios_e_contatos_mistos(self):
        for misto in (True, False):
            candles = [Leitura((i * 12, 60, 8, 20), 79, 20, False) for i in range(31)]
            for i in (0, 5, 30):
                candles[i] = Leitura((i * 12, 40, 8, 40), 79, 20, False)
            if misto:
                candles[0] = Leitura((0, 40, 8, 20), 40, 20, True)
            self.assertFalse(any(f.resistencia == 40 for f in identificar_faixas(candles)))
            candles[10] = Leitura((120, 40, 8, 40), 79, 20, False)
            self.assertTrue(any(f.resistencia == 40 for f in identificar_faixas(candles)))

    def test_corpo_e_pavio_do_mesmo_candle_contam_uma_vez(self):
        candles = [Leitura((i * 12, 60, 8, 20), 79, 20, False) for i in range(31)]
        for i in (0, 5):
            candles[i] = Leitura((i * 12, 40, 8, 22), 42, 20, True)
        self.assertFalse(any(f.resistencia is not None for f in identificar_faixas(candles)))

    def test_desvio_pequeno_com_muitos_contatos(self):
        candles = exemplo(31, 31)
        candles[15] = candles[15]._replace(altura_corpo=37)
        candles[16] = candles[16]._replace(altura_corpo=37)
        self.assertEqual(identificar_faixas(candles), [Faixa(0, 355, 50, 84)])

    def test_desvio_grande_interrompe_nivel(self):
        candles = exemplo(31, 31)
        candles[15] = candles[15]._replace(altura_corpo=48)
        faixas = identificar_faixas(candles)
        self.assertFalse(any(f.inicio <= 180 <= f.fim and f.resistencia is not None
                             for f in faixas))

    def test_niveis_coincidem_com_fechamentos_reais(self):
        candles = exemplo(33, 33)
        for i in range(16):
            candles[i] = candles[i]._replace(fechamento=54 if i % 2 == 0 else 80)
        self.assertEqual(identificar_faixas(candles), [Faixa(0, 379, 50, 84)])

    def test_resistencia_cortada_nao_invalida_suporte(self):
        candles = exemplo(31, 31)
        for i in range(1, 30, 4):
            candles[i] = candles[i]._replace(altura_corpo=40)
        self.assertEqual(identificar_faixas(candles), [Faixa(0, 355, None, 84)])

    def test_resistencia_com_mais_contatos(self):
        candles = exemplo(31, 31)
        for i in (0, 2, 4):
            candles[i] = candles[i]._replace(fechamento=35)
        self.assertEqual([f.resistencia for f in identificar_faixas(candles)
                          if f.resistencia is not None], [50])

    def test_prioriza_mais_toques_e_desempata_por_corpos(self):
        for pavio, tamanho, topo, fundo in [(4, 20, 50, 84), (15, 27, 50, 84)]:
            imagem = np.zeros((150, 400, 3), dtype=np.uint8)
            for i in range(31):
                x = 12 * i
                y = 50 if i % 2 == 0 else 85 - tamanho
                cor = (0, 200, 0) if i % 2 == 0 else (0, 0, 230)
                imagem[y:y+tamanho, x:x+8] = cor
                imagem[y-pavio:y+tamanho+pavio, x+3:x+5] = cor
            self.assertEqual(identificar_faixas(ler_candles(imagem)), [Faixa(0, 355, topo, fundo)])

    def test_limite_global(self):
        self.assertEqual(identificar_faixas(exemplo(30, 30)), [])
        self.assertEqual(identificar_faixas(exemplo(31, 31)), [Faixa(0, 355, 50, 84)])

    def test_limite_local_e_rompimento(self):
        self.assertEqual(identificar_faixas(exemplo(31, 10)), [])
        self.assertEqual(identificar_faixas(exemplo(31, 11)), [Faixa(0, 127, 50, 84)])

    def test_tendencia(self):
        self.assertEqual(identificar_faixas(exemplo(50, 0)), [])
