import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import avaliacoes
import ia_local
from analysis.entrada import Leitura, avaliar, estudar, preenchimento
from analysis.grafico import classificar_grafico
from analysis.movimento import analisar_estrutura, classificar_tendencia
from test_regiao import serie
from analysis.padroes import reconhecer, gap_medida, impulso, referencias
from analysis.regiao import Regiao, selecionar_regiao
from analysis.zones import Zona, AberturaM1
from models.candle import Candle
from monitor_testes import MonitorTestes, destacar_padrao
from analysis.padroes import Padrao


def vela(abre, fecha, superior=1, inferior=1):
    corpo = abs(abre-fecha)+1
    return Candle((0, min(abre,fecha)-superior, 10, corpo+superior+inferior),
                  fecha, corpo, fecha < abre)


class TestFormacoes(unittest.TestCase):
    def test_moldura_do_print_segue_apenas_a_formacao_fechada(self):
        b = [Candle((200+20*i, 40, 12, 30), 45, 10, True) for i in range(3)]
        for n, nome in enumerate(("Martelo", "Engolfo de alta", "Estrela da tarde"), 1):
            imagem = np.zeros((240, 400, 3), np.uint8)
            with patch("monitor_testes.cv.putText") as texto:
                destacar_padrao(imagem, b, Padrao(nome, n), (10, 2, 5), (276, 90, 12))
                self.assertEqual(texto.call_args.args[1], nome)
            self.assertTrue(imagem[80, 208+20*(3-n)].any())
            self.assertFalse(imagem[80, :206+20*(3-n)].any())
            self.assertFalse(imagem[:, 270:].any())
        imagem.fill(0)
        destacar_padrao(imagem, b, Padrao(), (0, 1, 0), (276, 90, 12))
        self.assertFalse(imagem.any())

    def test_entrada_na_abertura_em_duas_direcoes(self):
        # Resistência com fundos descendentes e sua imagem espelhada.
        b = serie()[:30]
        for i, d in [(17, 1), (22, 11), (27, 23)]:
            x, y, w, h = b[i].caixa
            b[i] = b[i]._replace(caixa=(x, y+d, w, h+i-17), fechamento=b[i].fechamento+d)
        b[16] = b[16]._replace(fechamento=118, caixa=(256, 114, 12, 20))
        for i in (15, 20, 25):
            x, y, w, h = b[i].caixa
            b[i] = b[i]._replace(caixa=(x, y-28+i, w, h+28-i))
        b.append(Candle((480, 94, 12, 15), 107, 4, False))
        espelho = [Candle((x, 301-y-h, w, h), 300-c.fechamento, c.altura_corpo, not c.alta)
                   for c in b for x, y, w, h in [c.caixa]]
        for velas, esperado in [(b, "PUT"), (espelho, "CALL")]:
            estrutura = analisar_estrutura(velas)
            nota = classificar_grafico(velas, estrutura=estrutura)
            tendencia = classificar_tendencia(velas, nota, estrutura)
            preco = velas[-1].fechamento
            leitura = estudar(velas, tendencia, preco)
            m = AberturaM1()
            self.assertFalse(m.atualizar((486, 100, 12), velas[:-1], 0))
            self.assertEqual(m.atualizar((502, preco, 12), velas, .2, leitura=leitura), esperado)

    def test_padroes(self):
        base = [vela(65,75)]*30
        for nome, final in (
            ("Martelo", [vela(100,97,1,9)]),
            ("Estrela cadente", [vela(80,83,10,1)]),
            ("Doji", [vela(80,80,9,9)]),
            ("Pião", [vela(80,82,5,5)]),
            ("Engolfo de alta", [vela(90,100),vela(100,87)]),
            ("Engolfo de baixa", [vela(90,80),vela(80,93)]),
            ("Estrela da manhã", [vela(85,100),vela(100,102),vela(102,88)]),
            ("Estrela da tarde", [vela(100,85),vela(85,83),vela(83,98)]),
            ("Harami", [vela(80,96),vela(92,88)]),
            ("Martelo + pião", [vela(100,97,1,9),vela(97,95,5,5)]),
        ):
            with self.subTest(nome):
                self.assertEqual(reconhecer(base+final).nome, nome)

    def test_qualidade_cor_e_espaco(self):
        base = [vela(65,75)]*30
        for compra in (True, False):
            b = base + [vela(100,97,1,9)]
            tipo, tendencia, direcao = "SUPORTE", "ALTA", "CALL"
            if not compra:
                b = [vela(200-v.abertura,200-v.fechamento,v.pavio_inferior,v.pavio_superior) for v in b]
                tipo, tendencia, direcao = "RESISTÊNCIA", "BAIXA", "PUT"
            r = Regiao(tipo,100,0)
            def ler(obstaculos=(), fluxo=None, t=tendencia):
                return avaliar(b,reconhecer(b),r,t,obstaculos,fluxo,b[-1].fechamento)
            self.assertEqual(ler().candidato,direcao)
            self.assertIsNone(ler(t="LATERAL").candidato)
            self.assertIsNone(ler(fluxo="Muito fluxo").candidato)
            self.assertIsNone(ler([90 if compra else 110]).candidato)
            b[-1] = vela(97,100,1,9) if compra else vela(103,100,9,1)
            self.assertEqual(ler().qualidade,"Aguardar")
            self.assertIsNone(ler().candidato)

    def test_preenchimento(self):
        r = Regiao("SUPORTE",100,0)
        for c, esperado in ((vela(86,91),"Sem toque"), (vela(89,95,1,7),"Só pavio"),
                            (vela(100,95),"Corpo na faixa"), (vela(90,105),"Rompimento")):
            self.assertEqual(preenchimento([c],r,15),esperado)

    def test_confluencia_vence_distancia(self):
        b = [vela(80,94)]*30
        faixas = [Zona(False,0,400,y-1,y+1,[5,90,180],[30,30]) for y in (100,110)]
        r = selecionar_regiao(b,"ALTA",faixas,[],[],500,100,chaves=(110,))
        self.assertEqual(r.y,110)
        self.assertIn("Candle-chave",r.confluencias)
        self.assertEqual(r.forca,"FORTE")

    def test_extremos_e_impulso(self):
        b = [vela(70,80)]*30 + [vela(100,97,1,9),vela(95,82)]
        self.assertIn(109,referencias(b))
        b += [vela(82,65,1,0)]
        self.assertEqual(impulso(b,82),"Impulsão")
        self.assertEqual(gap_medida(b),"Alta")

    def test_virada_unica_e_veto(self):
        b = [vela(70,80)._replace(caixa=(14*i,69,10,13)) for i in range(31)]
        for candidato, contexto, esperado in (("CALL","alta","CALL"),("PUT","baixa","PUT"),
                                               ("PUT","alta",False),("CALL","baixa",False)):
            m = AberturaM1()
            l = Leitura(candidato=candidato)
            with patch("analysis.zones.tendencia_m1",return_value=contexto):
                self.assertFalse(m.atualizar((425,80,10),b[:-1],0,leitura=l))
                self.assertEqual(m.atualizar((439,80,10),b,.3,leitura=l),esperado)
                self.assertFalse(m.atualizar((439,80,10),b,.5,leitura=l))


class TestAprendizado(unittest.TestCase):
    def test_print_do_conjunto_independe_de_entrada_quando_desmarcada(self):
        raiz = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("monitor_testes.PASTA", raiz))
        m = MonitorTestes()
        valores = {"Gráfico": "BOM", "Tendência": "ALTA", "Região": "SUPORTE", "Candle": "Martelo"}
        m.iniciar({campo: {valor} for campo, valor in valores.items()})
        def imagem():
            return np.zeros((200, 640, 3), np.uint8)
        for i, campo in enumerate(valores):
            m.observar(i, {**valores, campo: None, "Entrada": "COMPRA"}, True, imagem)
        self.assertEqual(m.total, 0)
        m.observar(4, {**valores, "Entrada": "AGUARDAR"}, True, imagem)
        self.assertEqual(m.total, 1)
        self.assertEqual(len(list(m.pasta.glob("*.png"))), 1)

    def test_filtros_e_medidas_no_png(self):
        raiz = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("monitor_testes.PASTA",raiz/"prints"))
        self.enterContext(patch("avaliacoes.BASE",raiz/"avaliacoes"))
        self.enterContext(patch("coleta.BASE",raiz/"graficos"))
        m = MonitorTestes()
        m.iniciar({"Candle":{"Martelo"},"Entrada":{"COMPRA"}})
        medidas = ia_local.medidas([vela(100,90)]*30)
        for k,entrada in enumerate(("AGUARDAR","COMPRA","COMPRA","COMPRA")):
            m.observar(k,{"Candle":"Martelo","Entrada":entrada},True,
                       lambda:np.zeros((200,640,3),np.uint8),medidas=medidas,ocorrencia=k//3)
        self.assertEqual(m.total,2)
        _,png,dados = avaliacoes.abrir(avaliacoes.listar()[0])
        self.assertEqual(dados["painel"],{"Candle":"Martelo"})
        dados["avaliacoes"]["Candle"] = dict(classe="Doji",motivos=["corpo"],nota="")
        avaliacoes.salvar(png,dados)
        self.assertEqual(list(ia_local.exemplos()),[(medidas,{"Candle":"Doji"})])

    def test_treino_local(self):
        ia = ia_local.Assistente()
        exemplos = [([float(i)]*40,{"Gráfico":"BOM" if i < 10 else "RUIM"}) for i in range(20)]
        with patch("ia_local.exemplos",return_value=exemplos):
            ia.treinar()
        self.assertEqual(ia.sugerir([1.1]*40),{"Gráfico":"BOM"})
        self.assertEqual(ia.sugerir([1.1]*40, campos=[]), {})
        self.assertEqual(ia.sugerir([18.7]*40),{"Gráfico":"RUIM"})
