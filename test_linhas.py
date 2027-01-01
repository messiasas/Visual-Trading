import unittest
from unittest.mock import MagicMock, patch

from analysis.grafico import classificar_grafico
from analysis.linhas import identificar_linhas, rompimento_recente
from analysis.support_resistance import cortes_repetidos
from analysis.zones import Zona, selecionar_zonas
from models.candle import Candle


def serie(baixa=False, contatos=(5, 14, 23)):
    velas = []
    for i in range(30):
        base = 200 - 2*i - (0 if i in contatos else 22)
        pavio = 15 if i == 14 else 2
        if baixa:
            topo = 300 - base
            vela = Candle((14*i, topo-pavio, 10, 16+pavio), topo+13, 14, False)
        else:
            vela = Candle((14*i, base-15, 10, 16+pavio), base-13, 14, True)
        velas.append(vela)
    return velas


class TestLinhas(unittest.TestCase):
    def test_dois_intermediarios_nas_diagonais(self):
        for baixa in (True, False):
            linhas = identificar_linhas(serie(baixa, (12, 15, 18)))
            self.assertEqual([l.tipo for l in linhas], ["LTB" if baixa else "LTA"])
            self.assertFalse(identificar_linhas(serie(baixa, (12, 14, 18))))

    def test_painel_aguarda_fechamento_da_diagonal(self):
        from interface import Painel
        for baixa in (True, False):
            for rompe in (True, False):
                b = serie(baixa)
                p = MagicMock()
                p.previa = p.marcacoes_m1 = p.linha_guia = None
                p.quadro_anterior = []
                p.relogio.atualizar.return_value.minute = 0
                p.eixo = None
                p.testes.ativo = False
                corte = Candle((420,110 if baixa else 165,10,20),
                               129 if baixa else 165,20,not baixa)
                volta = Candle((420,110,10,82),178 if baixa else 120,12,not baixa)
                with patch("interface.analisar_monitor") as analisar, patch(
                        "interface.messagebox.showerror") as erro:
                    for vela in (volta,corte,volta):
                        analisar.return_value = (None,b+[vela])
                        p.rastreador.atualizar.return_value = (425,vela.fechamento,10)
                        Painel.capturar(p)
                        erro.assert_not_called()
                        self.assertEqual(p.linhas, identificar_linhas(b))
                    analisar.return_value = (None,b+[corte if rompe else volta])
                    p.rastreador.atualizar.return_value = (439,150,10)
                    Painel.capturar(p)
                    erro.assert_not_called()
                    self.assertEqual(bool(p.linhas), not rompe)

    def test_inversao_cinco_toques_nao_supera_cortes_do_print(self):
        velas = serie()
        velas[-2:] = [Candle((392, 368, 10, 98), 439, 64, False),
                      Candle((406, 380, 10, 98), 392, 50, True)]
        zona = Zona(False, 0, 415, 416, 441, [5, 61, 117, 173, 229], [54, 4],
                    invertida=True)
        self.assertEqual(selecionar_zonas([zona], velas, None), [])

    def test_corte_unico_e_pullback_por_pavio_preservam_nivel(self):
        rompe = Candle((0, 80, 10, 42), 120, 40, False)
        retorno = Candle((14, 90, 10, 34), 103, 16, True)
        self.assertFalse(cortes_repetidos([rompe, retorno], 100))
        self.assertFalse(cortes_repetidos([retorno]*12, 100))

    def test_segundo_corte_mesma_cor_apos_dez_velas(self):
        corta = Candle((0, 80, 10, 42), 120, 40, False)
        toca = Candle((14, 90, 10, 34), 100, 16, True)
        self.assertTrue(cortes_repetidos([corta] + [toca]*11 + [corta], 100))

    def test_sem_referencia_exibe_nota_sem_liberar_sinal(self):
        from interface import Painel
        p = MagicMock()
        p.rastreador.atualizar.return_value = None
        p.previa = None
        velas = serie()
        with patch("interface.analisar_monitor", return_value=(None, velas + [
                velas[-1]._replace(caixa=(420, 50, 10, 200))])), \
                patch("interface.messagebox.showerror") as erro:
            Painel.capturar(p)
            erro.assert_not_called()
        self.assertEqual(p.qualidade, "BOM")
        self.assertFalse(p.abertura.atualizar.call_args.kwargs["avaliar_sinal"])

    def test_historico_termina_no_rompimento(self):
        for baixa in (True, False):
            velas = serie(baixa)
            corte = Candle((420, 110 if baixa else 165, 10, 20),
                           129 if baixa else 165, 20, not baixa)
            self.assertFalse(identificar_linhas(velas + [corte]))
            self.assertEqual(rompimento_recente(velas + [corte]), (identificar_linhas(velas)[0], 420))

    def test_desvio_final_pequeno_preserva_linha(self):
        velas = serie(contatos=(4, 11, 18, 25))
        velas[-1] = Candle((406, 132, 10, 18), 134, 14, True)
        linha, = identificar_linhas(velas)
        self.assertEqual(len(linha.contatos), 4)
        self.assertGreater(linha.ajuste, 0)

    def test_contracao_com_quatro_reacoes_limita_a_medio(self):
        velas = serie(contatos=(4, 11, 18, 25))
        linha, = identificar_linhas(velas)
        for i in range(20, 30):
            velas[i] = velas[i]._replace(altura_corpo=2)
        self.assertEqual(classificar_grafico(velas, linhas=()), "RUIM")
        self.assertEqual(classificar_grafico(velas, linhas=(linha,)), "MÉDIO")

    def test_cortes_opostos_eliminam_so_a_regiao_inferior(self):
        velas = serie()
        velas[-2:] = [Candle((392, 90, 10, 44), 110, 21, True),
                      Candle((406, 90, 10, 44), 130, 21, False)]
        zonas = [Zona(True, 0, 415, y, y, [5, 61, 117], [35, 35]) for y in (100, 120)]
        self.assertEqual(selecionar_zonas(zonas, velas, None), zonas[:1])

    def test_duas_direcoes_com_pavio_atravessando(self):
        for baixa, tipo in ((False, "LTA"), (True, "LTB")):
            linha, = identificar_linhas(serie(baixa))
            self.assertEqual(linha.tipo, tipo)
            self.assertEqual(len(linha.contatos), 3)
            self.assertEqual(linha.y(14*14+5), 128 if baixa else 172)

    def test_exige_terceira_reacao_confirmada(self):
        self.assertFalse(identificar_linhas(serie(contatos=(5, 14))))
        self.assertFalse(identificar_linhas(serie(contatos=(5, 14, 28))))
        self.assertFalse(identificar_linhas(serie()[:-1]))

    def test_corpo_rompe_apos_confirmacao(self):
        for baixa in (False, True):
            velas = serie(baixa)
            velas[-1] = Candle((406, 120 if baixa else 150, 10, 20),
                               139 if baixa else 150, 20, not baixa)
            self.assertFalse(identificar_linhas(velas))

    @patch("analysis.grafico._qualidade_regioes", return_value=0)
    def test_linha_contribui_sem_ignorar_mudanca_brusca(self, _):
        velas = serie()
        self.assertEqual(classificar_grafico(velas), "BOM")
        self.assertEqual(classificar_grafico(velas, linhas=()), "MÉDIO")
        velas[-1] = velas[-1]._replace(caixa=(406, 40, 10, 82))
        self.assertEqual(classificar_grafico(velas), "RUIM")
