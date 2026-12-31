import tkinter as tk
import unittest
from unittest.mock import Mock, patch

import numpy as np

from interface import Painel
from analysis.grafico import classificar_grafico, _qualidade_regioes
from models.candle import Candle
from vision.chart_tracker import orientar_zoom


class TestGrafico(unittest.TestCase):
    def test_reacoes_em_suporte_e_resistencia(self):
        # Dois fundos com afastamento e sua imagem espelhada.
        fundos = [70, 80, 100, 80, 60, 80, 100, 80, 60]
        suporte = [Candle((16*i, y-19, 12, 20), y-19, 20, True) for i, y in enumerate(fundos)]
        resistencia = [Candle((16*i, 150-y, 12, 20), 169-y, 20, False) for i, y in enumerate(fundos)]
        for velas in (suporte, resistencia):
            self.assertEqual(_qualidade_regioes(velas, 20), 3)
            self.assertEqual(_qualidade_regioes(velas[:-1], 20), 0)

    def test_toques_sem_afastamento(self):
        self.assertEqual(_qualidade_regioes(self.sequencia(30, (), corpo=5), 20), 0)

    def test_corpos_instaveis_com_alturas_iguais(self):
        velas = self.sequencia(30, ())
        for i in range(5):
            velas[i] = velas[i]._replace(altura_corpo=2)
        for i in range(6, 15):
            velas[i] = velas[i]._replace(altura_corpo=6)
        self.assertEqual(classificar_grafico(velas), "RUIM")

    def test_reacao_forte_compensa_pavios(self):
        velas = self.sequencia(30, (), corpo=10)
        for i in range(0, 30, 2):
            velas[i] = velas[i]._replace(altura_corpo=14)
        with patch("analysis.grafico._qualidade_regioes", return_value=3):
            self.assertEqual(classificar_grafico(velas), "BOM")
        with patch("analysis.grafico._qualidade_regioes", return_value=0):
            self.assertEqual(classificar_grafico(velas), "RUIM")

    @staticmethod
    def sequencia(n, eventos=(29,), corpo=16):
        return [Candle((i*16, 50, 12, 80 if i in eventos else 20), 50,
                       80 if i in eventos else corpo, True) for i in range(n)]

    def test_recuperacao_por_velas_fechadas(self):
        with patch("analysis.grafico._qualidade_regioes", return_value=3):
            for n, nota in ((0, "RUIM"), (9, "RUIM"), (10, "MÉDIO"),
                            (19, "MÉDIO"), (20, "BOM"), (30, "BOM")):
                velas = self.sequencia(30 + n)
                for quadro in (velas, velas[-30:], velas[-30:]):
                    self.assertEqual(classificar_grafico(quadro), nota, n)

    def test_novo_evento_reinicia_prazo(self):
        with patch("analysis.grafico._qualidade_regioes", return_value=3):
            for n, nota in ((0, "RUIM"), (9, "RUIM"), (10, "MÉDIO"), (20, "BOM")):
                self.assertEqual(classificar_grafico(self.sequencia(45+n, (29, 44))), nota)

    def test_prazo_nao_promove_grafico(self):
        with patch("analysis.grafico._qualidade_regioes", return_value=0):
            for n in (10, 19, 20, 30):
                self.assertEqual(classificar_grafico(self.sequencia(30+n, corpo=5)), "RUIM")
            self.assertEqual(classificar_grafico(self.sequencia(50)), "MÉDIO")

    def test_mudanca_brusca_pula_medio(self):
        velas = [Candle((i*16, 50, 12, 20), 52, 16, True) for i in range(30)]
        with patch("analysis.grafico._qualidade_regioes", return_value=3):
            self.assertEqual(classificar_grafico(velas), "BOM")
            velas.append(Candle((480, 50, 12, 79), 50, 79, True))
            self.assertEqual(classificar_grafico(velas), "BOM")
            velas[-1] = Candle((480, 50, 12, 80), 50, 80, True)
            self.assertIsNone(classificar_grafico(velas[-29:]))
            self.assertEqual(classificar_grafico(velas), "RUIM")
            velas[-1] = Candle((480, 50, 12, 80), 129, 80, False)
            self.assertEqual(classificar_grafico(velas), "RUIM")

    def test_criterios_provisorios(self):
        velas = [Candle((i*16, 50, 12, 20), 52, 16, True) for i in range(30)]
        self.assertIsNone(classificar_grafico(velas[:-1]))
        with patch("analysis.grafico._qualidade_regioes", return_value=3):
            self.assertEqual(classificar_grafico(velas), "BOM")
        with patch("analysis.grafico._qualidade_regioes", return_value=0):
            self.assertEqual(classificar_grafico(velas), "MÉDIO")
            self.assertEqual(classificar_grafico([c._replace(altura_corpo=5) for c in velas]), "RUIM")


class TestZoom(unittest.TestCase):
    def test_faixa_e_sentido_do_ajuste(self):
        for largura, aviso in ((8, "Aumente"), (11, "Aumente"), (12, "Zoom adequado"),
                               (13, "Zoom adequado"), (14, "Reduza"), (20, "Reduza")):
            velas = [Candle((0, 10, w, 15), 10, 15, True) for w in (4, largura, 30)]
            texto, adequado = orientar_zoom((0, 0, 500, 500), velas)
            self.assertTrue(texto.startswith(aviso))
            self.assertEqual(adequado, largura in (12, 13))

    def test_sem_referencia(self):
        for area in (None, (0, 0, 500, 500)):
            texto, adequado = orientar_zoom(area, [])
            self.assertFalse(adequado)
            self.assertIn("indisponível", texto)


class TestPainel(unittest.TestCase):
    @patch("interface.marcar_monitor")
    @patch("interface.zonas")
    @patch("interface.identificar_pivos")
    @patch("interface.classificar_grafico")
    def test_lateral_e_bloqueio(self, classificar, pivos, zonas, marcar):
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        tela = Mock(monitores=[{"width": 640, "height": 480}])
        tela.ultimo_frame = tela.capturar.return_value = np.zeros((480, 640, 4), dtype=np.uint8)
        painel = Painel(raiz, tela)
        painel.rastreador.atualizar = Mock(return_value=(500, 50, 12))
        painel.abertura.atualizar = Mock()
        for nota, cor, liberar in (("BOM", "#45e2b1", True), ("MÉDIO", "#ffda52", True),
                                    ("RUIM", "#ff6464", False), (None, "#b9c9db", False)):
            classificar.return_value = nota
            zonas.reset_mock()
            pivos.reset_mock()
            if painel.previa is None:
                painel.iniciar(1, tela.monitores[0])
                painel.abrir_previa()
                painel.previa.withdraw()
            else:
                raiz.after_cancel(painel.agendamento)
                painel.capturar()
            self.assertEqual(painel.lateral.pack_info()["side"], "right")
            self.assertEqual(painel.nota.cget("text"), nota or "—")
            self.assertEqual(painel.nota.cget("fg"), cor)
            self.assertEqual(zonas.called, liberar)
            self.assertEqual(pivos.called, liberar)
            self.assertEqual(painel.abertura.atualizar.call_args.kwargs["avaliar_sinal"], liberar)
        painel.parar()

    @patch("interface.messagebox.showerror")
    @patch("interface.marcar_monitor")
    def test_iniciar_parar_e_reiniciar(self, marcar, erro):
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        tela = Mock(monitores=[{"width": 640, "height": 480}])
        tela.capturar.return_value = np.zeros((480, 640, 4), dtype=np.uint8)
        painel = Painel(raiz, tela)
        for _ in range(2):
            painel.botoes[0].invoke()
            erro.assert_not_called()
            self.assertEqual([w.cget("text") for w in raiz.pack_slaves()
                              if isinstance(w, tk.Button)], ["Ver marcações", "Parar"])
            self.assertIn(painel.zoom, raiz.pack_slaves())
            self.assertIsNotNone(painel.agendamento)
            painel.botao_parar.invoke()
            self.assertIsNone(painel.agendamento)
            self.assertIn(painel.opcoes, raiz.pack_slaves())
            self.assertNotIn(painel.zoom, raiz.pack_slaves())
