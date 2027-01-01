import unittest
from unittest.mock import patch

from analysis.movimento import analisar_estrutura, classificar_tendencia, forca_movimento, fluxo_chegada
from analysis.grafico import classificar_grafico, _qualidade_regioes
from models.candle import Candle


def ondas(passo=0, estreita=False):
    velas = []
    for i in range(48):
        fase = abs(i%10-5)
        y = 300-passo*i+round(fase*(14-i*.18 if estreita else 10))
        velas.append(Candle((16*i, y-3, 12, 16), y, 10, True))
    return velas


def chegada(passos, sentido=1, escala=1):
    velas = []
    y = 500*escala
    for i, passo in enumerate([2]*23 + passos):
        fim = y + sentido*passo*escala
        h = max(20, abs(passo)+4)*escala
        velas.append(Candle((i*15, min(y,fim)-escala, 10, h), fim,
                            abs(fim-y)+1, fim < y))
        y = fim
    return velas


class TestFluxo(unittest.TestCase):
    def test_cinco_chegadas_em_ambos_os_sentidos(self):
        for nome, passos in (
            ("Pouco fluxo", [4,5,-3,2,4,3,2]),
            ("Exaustão", [4,5,6,4,5,4,36]),
            ("Ganhando força", [8,12,13,-9,-4,12,16]),
            ("Fluxo aumentando", [3,4,5,6,9,13,18]),
            ("Muito fluxo", [15,14,16,14,15,15,14]),
        ):
            for tipo, sentido in (("SUPORTE",1), ("RESISTÊNCIA",-1)):
                for escala in (1,2):
                    with self.subTest(nome=nome, tipo=tipo, escala=escala):
                        b = chegada(passos, sentido, escala)
                        forca = analisar_estrutura(b).forca
                        nivel = b[-1].fechamento
                        self.assertEqual(fluxo_chegada(b,tipo,nivel,forca), nome)
                        self.assertIsNone(fluxo_chegada(b,tipo,b[-7].fechamento,forca))

    def test_limites_de_chegada(self):
        b = chegada([15]*7)
        for tipo in ("RESISTÊNCIA", "LTA", "LTB", "RRC"):
            self.assertIsNone(fluxo_chegada(b,tipo,b[-1].fechamento,"Forte"))
        self.assertIsNone(fluxo_chegada(b[-5:],"SUPORTE",b[-1].fechamento,"Forte"))
        b = chegada([15]*6 + [-12])
        self.assertIsNone(fluxo_chegada(b,"SUPORTE",b[-1].fechamento,"Forte"))


class TestMovimento(unittest.TestCase):
    def test_guia_em_correcao_e_rompimento(self):
        from analysis.movimento import avancos_mesmo_grafico, projetar_linha
        for passo, direcao in ((2,"ALTA"), (-2,"BAIXA")):
            b = ondas(passo)
            tipo = "LTA" if passo > 0 else "LTB"
            linha = next(l for l in analisar_estrutura(b).linhas if l.tipo == tipo)
            y = round(linha.y(774))
            v = b + [Candle((768,y-20,12,41), y, 4, passo < 0)]
            self.assertEqual(avancos_mesmo_grafico(b, v), 1)
            self.assertEqual(avancos_mesmo_grafico(v, v), 0)
            self.assertIsNone(avancos_mesmo_grafico(b, ondas(-passo)))
            guia = projetar_linha(linha, b, v, 1)
            for deslocamento, esperado in [(0,direcao), (7*passo,"TRANSIÇÃO")]:
                v[-1] = v[-1]._replace(fechamento=y+deslocamento)
                self.assertEqual(classificar_tendencia(v, "BOM", analisar_estrutura(v),
                                 anterior=direcao, linha=guia), esperado)

    def test_novo_extremo_contrario_sem_diagonal(self):
        from analysis.movimento import _continuidade
        from analysis.pivos import Pivo
        b = ondas(2)
        pivos = [Pivo(b[i], topo) for i,topo in ((30,False),(35,True),(40,False),(45,True))]
        self.assertEqual(_continuidade(b,"ALTA",None,pivos,"alta",16),"ALTA")
        b[45] = b[45]._replace(caixa=(720,280,12,16))
        pivos[-1] = Pivo(b[45], True)
        self.assertEqual(_continuidade(b,"ALTA",None,pivos,"estrutura indefinida",16),"TRANSIÇÃO")

    def test_pausa_depois_de_romper_diagonal(self):
        from analysis.movimento import _pausa_apos_rompimento
        for passo in (2, -2):
            b = ondas(passo)
            for y in (300, 301, 302):
                b.append(Candle((16*len(b), y-5, 12, 16), y, 5, passo < 0))
            self.assertFalse(_pausa_apos_rompimento(b[:-1], 16))
            self.assertTrue(_pausa_apos_rompimento(b, 16))
            e = analisar_estrutura(b)
            self.assertEqual(classificar_tendencia(b, "MÉDIO", e), "INDEFINIDA")
            self.assertIsNone(classificar_tendencia(b, "RUIM", e))
            y = 300 + 12*passo
            b.append(Candle((16*len(b), y-5, 12, 16), y, 5, passo < 0))
            self.assertFalse(_pausa_apos_rompimento(b, 16))

    def test_reteste_sem_antecipar_quarto_pivo(self):
        from analysis.linhas import Linha
        from analysis.movimento import _reteste_recente
        linha = Linha("LTA", ((6, 130), (86, 120), (166, 110)))
        teste = Candle((240, 85, 12, 20), 100, 14, False)
        volta = Candle((256, 88, 12, 16), 90, 11, True)
        self.assertTrue(_reteste_recente(linha, [teste, volta], 20))
        self.assertFalse(_reteste_recente(linha, [teste, volta._replace(fechamento=96)], 20))
        self.assertEqual(len(linha.contatos), 3)

    def test_canais_e_direcoes(self):
        for passo, direcao in [(0, "LATERAL"), (2, "ALTA"), (-2, "BAIXA")]:
            with self.subTest(direcao=direcao):
                b = ondas(passo)
                e = analisar_estrutura(b)
                self.assertEqual(e.canal.tipo, direcao)
                self.assertTrue(0 <= e.canal.posicao <= 1)
                self.assertLess(e.canal.superior.y(500), e.canal.meio(500))
                self.assertLess(e.canal.meio(500), e.canal.inferior.y(500))
                self.assertEqual(classificar_tendencia(b, classificar_grafico(b), e), direcao)

    def test_estreitamento_sem_direcao_confirmada(self):
        b = ondas(0, True)
        e = analisar_estrutura(b)
        self.assertTrue(e.canal.estreitando)
        self.assertEqual(classificar_tendencia(b, "MÉDIO", e), "INDEFINIDA")

    @patch("analysis.movimento.tendencia_m1")
    def test_bloqueio(self, avaliar):
        for nota in ("RUIM", None):
            self.assertIsNone(classificar_tendencia(ondas(2), nota, None))
        self.assertEqual(classificar_tendencia(ondas()[:29], "BOM", None), "SEM DADOS")
        avaliar.assert_not_called()

    def test_quebra_de_continuidade(self):
        b = ondas(2)
        b[-1] = b[-1]._replace(caixa=(2000, 200, 12, 16))
        self.assertEqual(classificar_tendencia(b, "BOM", analisar_estrutura(b)), "SEM DADOS")

    def test_reacao_organizada_contra_queda(self):
        ys = [200 + 6*i for i in range(40)] + [434 - 7*i for i in range(15)]
        b = [Candle((16*i, y, 12, 16), y, 13, True) for i,y in enumerate(ys)]
        self.assertEqual(classificar_tendencia(b, "MÉDIO", analisar_estrutura(b)), "TRANSIÇÃO")

    @patch("analysis.movimento.tendencia_m1", return_value="estrutura indefinida")
    def test_correcao_curta_sem_diagonal(self, _):
        for sinal, direcao in ((1, "ALTA"), (-1, "BAIXA")):
            ys = [400 - sinal*3*i for i in range(45)] + [400 - sinal*(132-i) for i in range(15)]
            b = [Candle((16*i, y, 12, 16), y, 13, True) for i,y in enumerate(ys)]
            e = analisar_estrutura(b)
            self.assertFalse(e.linhas)
            self.assertEqual(classificar_tendencia(b, "MÉDIO", e), direcao)

    @patch("analysis.movimento.tendencia_m1", return_value="baixa")
    def test_lta_quatro_toques_tem_prioridade_visual(self, _):
        b = ondas(2)
        e = analisar_estrutura(b)
        self.assertGreaterEqual(len(e.linhas[0].contatos), 4)
        self.assertEqual(classificar_tendencia(b, "BOM", e), "ALTA")

    def test_limite_de_sessenta(self):
        b = ondas(2) + ondas(-2)[-12:]
        b = [c._replace(caixa=(i*16, *c.caixa[1:])) for i,c in enumerate(b)]
        self.assertEqual(analisar_estrutura(ondas()+b), analisar_estrutura(b))
        self.assertEqual(classificar_grafico(ondas()+b), classificar_grafico(b))

    def test_confluencia_m15_reforca_apenas_uma_vez(self):
        fundos = [70, 80, 100, 80, 75, 80, 100, 80, 75]
        b = [Candle((16*i, y-19, 12, 20), y, 20, False) for i,y in enumerate(fundos)]
        self.assertEqual(_qualidade_regioes(b, 20), 2)
        self.assertEqual(_qualidade_regioes(b, 20, extremos=(99, 100)), 3)

    def test_desaceleracao(self):
        b = [Candle((16*i, y, 12, 16), y, 16, True)
             for i,y in enumerate([200-i*12 for i in range(12)])]
        self.assertEqual(forca_movimento(b, 16), "Forte")
        self.assertEqual(forca_movimento(b[:6]+[b[5]]*6, 16), "Desacelerando")

    def test_canal_direcional_rompido(self):
        b = ondas(2)
        b.append(Candle((768, 340, 12, 40), 379, 40, False))
        self.assertIsNone(analisar_estrutura(b).canal)
