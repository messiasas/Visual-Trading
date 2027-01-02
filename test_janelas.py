import tkinter as tk
import unittest
from unittest.mock import Mock, patch

import numpy as np

from capture.janelas import CapturaJanela, Janela
from interface import Painel


class TestJanelas(unittest.TestCase):
    def setUp(self):
        self.origem = Janela(10, 20, "IQ Option")

    def test_identificador_reutilizado(self):
        with patch("capture.janelas._pid", return_value=21):
            with self.assertRaises(RuntimeError):
                self.origem.verificar()

    def test_quadro_repetido_minimizado_ou_antigo(self):
        c = CapturaJanela.__new__(CapturaJanela)
        c.janela = Mock()
        c.controle = Mock()
        c.encerrada = False
        c.controle.is_finished.return_value = False
        c.janela.minimizada.return_value = False
        c.ultima = None
        f = np.zeros((80,100,4), np.uint8)
        c.pendente = 5, f
        with patch("capture.janelas.perf_counter", return_value=5.2) as relogio:
            self.assertIs(c.capturar(None), f)
            self.assertIsNone(c.capturar(None))
            c.pendente = 5.1, f
            c.janela.minimizada.return_value = True
            self.assertIsNone(c.capturar(None))
            self.assertTrue(c.sem_imagem())
            c.janela.minimizada.return_value = False
            relogio.return_value = 8
            self.assertIsNone(c.capturar(None))
            self.assertTrue(c.sem_imagem())

    def test_so_reutiliza_amostra_recente_inedita_e_da_mesma_resolucao(self):
        c = CapturaJanela.__new__(CapturaJanela)
        c.janela = Mock()
        c.janela.minimizada.return_value = False
        c.controle = Mock()
        c.encerrada = False
        c.controle.is_finished.return_value = False
        f = np.zeros((80, 100, 4), np.uint8)
        with patch("capture.janelas.perf_counter", return_value=10.1):
            for t, anterior, valido in [(9.8, f, True), (9.5, f, False),
                                        (9.8, f[:60], False), (9.7, f, False)]:
                c.ultima = 9.7
                c.pendente = 10, f.copy(), (t, anterior)
                self.assertIsNotNone(c.capturar(None))
                self.assertIs(c.amostra_anterior, anterior if valido else None)

    def test_paineis_independentes(self):
        class Fonte(CapturaJanela):
            def __init__(self, janela):
                self.janela = janela
                self.ultimo_frame = np.zeros((480,640,4), np.uint8)
                self.fechar = Mock()

            def capturar(self, _):
                return self.ultimo_frame

        self.enterContext(patch("interface.CapturaJanela", Fonte))
        erro = self.enterContext(patch("interface.messagebox.showerror"))
        raiz = tk.Tk()
        raiz.withdraw()
        tela = Mock(monitores=[])
        painel = Painel(raiz, tela)
        self.addCleanup(painel.fechar)
        painel.abrir_plataforma(self.origem)
        outra = Janela(11, 22, "IQ Option")
        painel.abrir_plataforma(outra)
        segundo = painel.paineis[11]
        segundo.janela.withdraw()
        painel.abrir_plataforma(outra)
        self.assertEqual(len(painel.paineis), 2)
        self.assertIsNot(painel.testes, segundo.testes)
        self.assertIsNot(painel.rastreador, segundo.rastreador)
        self.assertIsNot(painel.tela.ultimo_frame, segundo.tela.ultimo_frame)
        terceira = Janela(12, 23, "IQ Option")
        self.assertEqual(segundo.botao_janela.winfo_manager(), "pack")
        with patch("interface.listar_janelas", return_value=[terceira]), \
                patch.object(Janela, "minimizada", return_value=False):
            segundo.botao_janela.invoke()
            seletor = painel.seletor
            analisar = next(b for lista in seletor.winfo_children()
                            for linha in lista.winfo_children() for b in linha.winfo_children()
                            if isinstance(b, tk.Button) and b["text"] == "Analisar")
            analisar.invoke()
        terceiro = painel.paineis[12]
        self.assertIsNone(painel.seletor)
        self.assertIs(terceiro.principal, painel)
        self.assertTrue(terceiro.janela.winfo_ismapped())
        self.assertGreater(terceiro.janela.winfo_height(), 200)
        self.assertEqual(terceiro.botao_janela.winfo_manager(), "pack")
        terceiro.janela.withdraw()
        segundo.abrir_plataforma(terceira)
        self.assertEqual(terceiro.janela.state(), "normal")
        self.assertEqual(len(painel.paineis), 3)
        with patch.object(terceiro.tela, "sem_imagem", return_value=True):
            terceiro.ver.invoke()
            self.assertTrue(terceiro.previa_pendente)
            self.assertIsNone(terceiro.previa)
            terceiro.janela.after_cancel(terceiro.agendamento)
            terceiro.capturar()
            self.assertFalse(terceiro.previa_pendente)
            self.assertTrue(terceiro.previa.winfo_ismapped())
            self.assertIsNone(segundo.previa)
        fonte = segundo.tela
        segundo.botao_parar.invoke()
        fonte.fechar.assert_called_once()
        self.assertEqual(list(painel.paineis), [10, 12])
        self.assertIsNotNone(terceiro.agendamento)
        terceiro.botao_parar.invoke()
        self.assertEqual(list(painel.paineis), [10])
        self.assertIsNotNone(painel.agendamento)
        painel.parar()
        self.assertIs(painel.tela, tela)
        self.assertFalse(painel.paineis)
        erro.assert_not_called()
