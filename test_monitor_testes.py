from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
import unittest
from unittest.mock import Mock, patch

import cv2 as cv
import numpy as np

from interface import Painel
from monitor_testes import MonitorTestes, ler_dados
from analysis.simulacao import Marca
from analysis.regiao import MarcacoesM1
from models.candle import Candle


class TestCapturas(unittest.TestCase):
    def test_escolha_congelada_ate_o_fechamento(self):
        self.m.iniciar({"Entrada": {"COMPRA", "VENDA"}})
        antigas = [Candle((12*i, 20+i, 8, 18), 33+i, 10, False) for i in range(30)]
        memoria = MarcacoesM1(antigas, 364, (), [], [],
                              marca=Marca("Abertura","COMPRA",62,.3,"LTA","Pouco fluxo"))
        escolha = {"Entrada":"COMPRA", "Candle":None, "Modalidade":"Abertura"}
        self.m.observar(0, escolha, True, self.render, ocorrencia="a", memoria=memoria)
        escolha["Entrada"] = "VENDA"
        self.m.observar(1, escolha, True, self.render, ocorrencia="a", memoria=memoria)
        fim = Candle((360, 40, 8, 49), 80, 19, False, "a")
        self.m.fechar_entrada(59, fim._replace(identificador="b"), antigas, self.render)
        self.render.assert_not_called()
        quadro = lambda: np.zeros((180,640,3),np.uint8)
        self.m.fechar_entrada(60, fim, antigas, quadro)
        self.assertEqual(self.m.total, 1)
        png = next(self.destino.rglob("*.png")).read_bytes()
        self.assertEqual(ler_dados(png)["painel"]["Entrada"], "COMPRA")
        imagem = cv.imdecode(np.frombuffer(png, np.uint8), cv.IMREAD_COLOR)
        for y in (30,98):
            self.assertGreater(imagem[y,364,0], 200)
        self.m.observar(60, escolha, True, self.render, ocorrencia="b", memoria=memoria)
        self.assertIsNotNone(self.m.pendente)
        self.m.interromper()
        self.assertIsNone(self.m.pendente)

    def test_preco_do_pavio_reprojetado_no_fechamento(self):
        self.m.iniciar({"Modalidade":{"Pavio"}})
        antigas = [Candle((12*i,20+i,8,18),33+i,10,False) for i in range(30)]
        memoria = MarcacoesM1(antigas,364,(),[],[],
                              marca=Marca("Pavio","VENDA",40,11,"LTB","Exaustão"))
        self.m.observar(11,{"Entrada":"VENDA","Modalidade":"Pavio","Candle":None},
                        True,self.render,ocorrencia="a",memoria=memoria)
        novas = [Candle((12*i+4,50+2*i,8,36),76+2*i,20,False) for i in range(30)]
        fim = Candle((364,80,8,76),150,16,False,"a")
        self.m.fechar_entrada(60,fim,novas,lambda: np.zeros((180,640,3),np.uint8))
        imagem = cv.imread(str(next(self.destino.rglob("*.png"))))
        self.assertTupleEqual(tuple(imagem[90,368]), (255,246,0))
        self.assertFalse(imagem[150,368].any())

    def setUp(self):
        self.destino = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("monitor_testes.PASTA", self.destino))
        self.m = MonitorTestes()
        self.m.iniciar({"Gráfico": {"BOM", "MÉDIO"}}, 180)
        self.render = Mock(return_value=np.zeros((60, 640, 3), np.uint8))

    def ler(self, segundo, nota="BOM", tendencia=None, regiao=None, continuo=True):
        self.m.observar(segundo, {"Gráfico": nota, "Tendência": tendencia,
                                  "Região": regiao}, continuo, self.render)

    def test_alternancia_e_limite(self):
        for i in range(180):
            self.ler(i, "MÉDIO" if i%2 else "BOM")
        self.assertEqual(self.m.total, 1)
        self.ler(180)
        self.assertEqual(self.m.total, 2)
        for i in range(181, 180*32):
            self.ler(i)
        self.assertEqual(self.render.call_count, 30)
        self.assertEqual(len(list(self.destino.rglob("*.png"))), 30)
        self.assertFalse(self.m.ativo)

    def test_interrupcoes_preservam_espacamento(self):
        self.ler(0)
        self.ler(6, "RUIM")
        self.ler(7, continuo=False)
        self.m.interromper()
        self.ler(179.9)
        self.assertEqual(self.m.restante, 1)
        self.assertEqual(self.m.total, 1)
        self.ler(180)
        self.assertEqual(self.m.total, 2)
        self.m.iniciar({"Gráfico":{"BOM"}}, 90)
        self.ler(181)
        self.assertEqual(self.m.total, 1)

    def test_imediato_exige_todas_as_colunas(self):
        self.m.iniciar({"Gráfico":{"BOM","MÉDIO"}, "Tendência":{"ALTA"}, "Região":{"SUPORTE"}})
        self.ler(0, "RUIM", "ALTA", "SUPORTE")
        self.ler(1, "BOM", "BAIXA", "SUPORTE")
        self.ler(2, "MÉDIO", "ALTA", None)
        self.render.assert_not_called()
        self.ler(3, "MÉDIO", "ALTA", "SUPORTE")
        self.ler(4, "BOM", "ALTA", "SUPORTE")
        self.assertEqual(self.m.total, 1)
        self.ler(5, "BOM", "ALTA", "LTA")
        self.ler(6, "BOM", "ALTA", "SUPORTE")
        self.assertEqual(self.m.total, 2)

    def test_aguarda_filtros_apos_intervalo(self):
        self.m.iniciar({"Gráfico":{"BOM","MÉDIO"}, "Tendência":{"ALTA"}, "Região":{"SUPORTE"}}, 60)
        self.ler(0, "BOM", "ALTA", None)
        self.render.assert_not_called()
        self.ler(5, "BOM", "ALTA", "SUPORTE")
        self.assertEqual(self.m.total, 1)
        self.ler(40, "MÉDIO", "ALTA", "SUPORTE")
        self.ler(65, "MÉDIO", "BAIXA", "SUPORTE")
        self.assertEqual(self.m.total, 1)
        self.assertEqual(self.m.restante, 0)
        self.ler(80, "MÉDIO", "ALTA", "SUPORTE")
        self.assertEqual(self.m.total, 2)
        self.assertEqual(self.m.restante, 60)

    def test_painel_sem_previa(self):
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        tela = Mock(monitores=[], ultimo_frame=np.zeros((120,640,4), np.uint8))
        painel = Painel(raiz, tela)
        painel.botao_testes.invoke()
        def widgets(w):
            for filho in w.winfo_children():
                yield filho
                yield from widgets(filho)
        botoes = {w.cget("text"): w for w in widgets(painel.config_testes)
                  if isinstance(w, (tk.Button, tk.Checkbutton))}
        entradas = [w for w in widgets(painel.config_testes) if isinstance(w, tk.Entry)]
        for campo, valor in zip(entradas, ("1", "15")):
            campo.delete(0, tk.END)
            campo.insert(0, valor)
        for nome in ("BOM", "MÉDIO", "LTA", "Iniciar nova sessão"):
            botoes[nome].invoke()
        self.assertEqual(painel.testes.filtros, {"Gráfico":{"BOM","MÉDIO"}, "Região":{"LTA"}})
        self.assertEqual(painel.testes.intervalo, 75)
        painel.area = None
        painel.leituras = []
        painel.linhas = ()
        painel.qualidade = "BOM"
        painel.ativo = (200, 60, 12)
        painel.abertura = Mock(id_atual="M1:2")
        for i in range(181):
            painel.testes.observar(i, {"Gráfico":"BOM","Região":"LTA"}, True,
                                   lambda: painel.quadro_marcado(original=True))
        imagem = cv.imdecode(np.frombuffer(next(painel.testes.pasta.glob("*.png")).read_bytes(),
                                           np.uint8), cv.IMREAD_COLOR)
        self.assertEqual(imagem.shape, (188,640,3))
        self.assertTrue(imagem[:120].any())
        self.assertTrue(imagem[120:].any())
        painel.parar()
        self.assertEqual(painel.testes.total, 3)
        self.assertIsNone(painel.testes.ultimo)
