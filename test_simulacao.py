import unittest
from unittest.mock import patch

import numpy as np

from analysis.regiao import MarcacoesM1
from analysis.simulacao import Contato, detectar, preparar
from analysis.zones import Zona
from interface import Painel
from models.candle import Candle
from monitor_testes import desenhar_marca


class TestSimulacao(unittest.TestCase):
    def setUp(self):
        self.compra = Contato("LTA", "COMPRA", "Pouco fluxo", 100, 3, True, 115)
        self.venda = Contato("LTB", "VENDA", "Exaustão", 100, 3, True, 85)

    def test_abertura_exige_virada_e_respeito(self):
        for contato in (self.compra, self.venda):
            self.assertIsNone(detectar([contato], 100, 0))
            self.assertIsNone(detectar([contato], 106, .1, True))
            self.assertIsNone(detectar([contato], 100, 4, True))
            marca = detectar([contato], 101, .2, True)
            self.assertEqual((marca.modalidade, marca.direcao), ("Abertura", contato.direcao))

    def test_pavio_antes_de_29_sem_aguardar_recuo(self):
        for contato, y, curto in ((self.compra, 116, 105), (self.venda, 84, 95)):
            self.assertIsNone(detectar([contato], curto, 5))
            self.assertIsNone(detectar([contato], y, 29))
            marca = detectar([contato], y, 28.999)
            self.assertEqual((marca.modalidade, marca.preco), ("Pavio", y))
            imagem = np.zeros((380, 480, 3), np.uint8)
            desenhar_marca(imagem, marca, (85, 60, 12), sy=2, dy=15)
            self.assertTupleEqual(tuple(imagem[2*y+15,85]), (255,246,0))
            self.assertFalse(imagem[60,85].any())

    def test_sem_padrao_nem_regiao_atual_nao_apaga_marca(self):
        p = Painel.__new__(Painel)
        p.ativo, p.qualidade, p.tendencia = (95, 80, 12), "BOM", "ALTA"
        p.leitura = p.regiao = None
        p.marcacoes_m1 = MarcacoesM1([], 95, (), [], [], marca=detectar([self.compra], 116, 8))
        dados = p.dados_painel()
        self.assertEqual((dados["Entrada"], dados["Modalidade"]), ("COMPRA", "Pavio"))
        self.assertIsNone(dados["Candle"])

    @patch("analysis.simulacao.tendencia_m1", return_value="alta")
    @patch("analysis.simulacao.fluxo_chegada", return_value="Pouco fluxo")
    def test_vetos_e_faixa_de_pavios(self, fluxo, pivos):
        velas = [Candle((i*12,80,10,36),100,16,False) for i in range(30)]
        z = Zona(False,0,350,98,102,[5,125,245],[])
        def ler():
            return preparar(velas, "ALTA", "Fraco", (), [z], 365)
        self.assertEqual(ler()[0].externo, 115)
        z.invertida = True
        self.assertFalse(ler())
        z.invertida = False
        for f in (None, "Forte", "Ganhando força"):
            fluxo.return_value = f
            self.assertFalse(ler())
        fluxo.return_value = "Exaustão"
        pivos.return_value = "baixa"
        self.assertFalse(ler())
