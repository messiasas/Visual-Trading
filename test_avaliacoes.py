import tkinter as tk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import numpy as np

import avaliacoes as base
from galeria_testes import Galeria
from monitor_testes import MonitorTestes


class TestAvaliacoes(unittest.TestCase):
    def setUp(self):
        pasta = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("monitor_testes.PASTA", pasta / "prints"))
        self.enterContext(patch("avaliacoes.BASE", pasta / "treino"))
        self.valores = {"Gráfico": "MÉDIO", "Tendência": "BAIXA", "Região": "RESISTÊNCIA"}
        monitor = MonitorTestes()
        monitor.iniciar({"Gráfico": ["MÉDIO"]})
        monitor.observar(0, dict(self.valores, Janela="345"), True,
                         lambda: np.zeros((600, 1500, 3), np.uint8))
        self.caminho, = base.listar()

    def test_painel_e_correcao_independentes(self):
        imagem, png, dados = base.abrir(self.caminho)
        self.assertEqual(dados["painel"], self.valores)
        self.assertFalse(dados["avaliacoes"])
        self.assertFalse(base.leitura(imagem*0))
        dados["avaliacoes"]["Tendência"] = dict(classe="ALTA", motivos=["ascendentes"], nota="Reteste")
        base.salvar(png, dados)
        self.assertEqual(base.abrir(self.caminho)[2], dados)
        self.assertIn("Tendência · Iguais 0 · Diferentes 1", base.resumo())
        self.assertIn("Topos e fundos ascendentes (1)", base.resumo())
        self.assertEqual(self.caminho.read_bytes(), png)
        self.assertEqual((base.BASE / dados["id"] / "print.png").read_bytes(), png)
        dados["avaliacoes"]["Tendência"]["motivos"] = ["pavios_curtos"]
        with self.assertRaises(ValueError):
            base.salvar(png, dados)

    def galeria(self):
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        return Galeria(Mock(treino=raiz))

    def test_expandir_e_restaurar_preserva_avaliacao(self):
        g = self.galeria()
        g.janela.update_idletasks()
        self.assertFalse(g.janela.transient())
        self.assertTrue(all(g.janela.resizable()))
        g.campos["Região"][1].set("SUPORTE")
        g.ponto = [200, 100]
        antes = g.valores()
        g.expandir.invoke()
        g.janela.update_idletasks()
        self.assertTrue(g.janela.attributes("-fullscreen"))
        self.assertEqual(g.valores(), antes)
        g.tela_cheia(False)
        g.janela.update_idletasks()
        self.assertFalse(g.janela.attributes("-fullscreen"))
        self.assertEqual(g.valores(), antes)

    def test_salvar_vazio_confirma_painel(self):
        g = self.galeria()
        g.salvar_btn.invoke()
        itens = base.abrir(self.caminho)[2]["avaliacoes"]
        self.assertEqual({k: v["classe"] for k, v in itens.items()}, self.valores)
        self.assertEqual(g.valores(), itens)
        self.assertEqual(base.resumo().count("Iguais 1"), 3)

    def test_sem_regiao_e_nota(self):
        with patch("avaliacoes.leitura", return_value={"Gráfico": "BOM", "Tendência": None, "Região": None}):
            g = self.galeria()
            g.campos["Gráfico"][3].insert(0, "Concordo")
            g.salvar()
            itens = base.abrir(self.caminho)[2]["avaliacoes"]
            self.assertEqual(itens["Região"]["classe"], "SEM REGIÃO")
            self.assertEqual(itens["Gráfico"]["nota"], "Concordo")
            self.assertNotIn("Tendência", itens)

    def test_sem_leitura_exige_classe_e_parcial_nao_completa(self):
        with patch("avaliacoes.leitura", return_value={}), patch("galeria_testes.messagebox.showwarning") as aviso:
            g = self.galeria()
            g.salvar()
            aviso.assert_called_once()
            self.assertFalse(base.BASE.exists())
        g.abrir(0)
        g.campos["Gráfico"][1].set("BOM")
        g.salvar()
        self.assertEqual(list(base.abrir(self.caminho)[2]["avaliacoes"]), ["Gráfico"])

    def test_galeria_edicao(self):
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        painel = Mock(treino=raiz)
        galeria = Galeria(painel)
        for campo, valor in self.valores.items():
            galeria.campos[campo][1].set(valor)
        galeria.campos["Gráfico"][3].insert(0, "Pavios longos")
        painel.escolher_motivos.return_value = ["excesso_pavios"]
        galeria.editar("Gráfico")
        galeria.area = (10, 10, .5, .5)
        galeria.marcar(Mock(x=110, y=60))
        galeria.salvar()
        galeria.abrir(0)
        self.assertEqual(galeria.ponto, [200, 100])
        self.assertEqual(galeria.valores()["Gráfico"]["motivos"], ["excesso_pavios"])
        self.assertEqual(galeria.valores()["Gráfico"]["nota"], "Pavios longos")
        galeria.campos["Tendência"][1].set("TRANSIÇÃO")
        galeria.salvar()
        self.assertEqual(base.abrir(self.caminho)[2]["avaliacoes"]["Tendência"]["classe"], "TRANSIÇÃO")
        self.assertEqual(len(list(base.BASE.iterdir())), 1)
