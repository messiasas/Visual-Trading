import tkinter as tk
import unittest
from unittest.mock import Mock, patch

import numpy as np

from interface import Painel
from analysis.entrada import Leitura
from analysis.padroes import Padrao
from analysis.grafico import classificar_grafico, _qualidade_regioes
from models.candle import Candle
from analysis.regiao import Regiao
from vision.chart_tracker import orientar_zoom


class TestGrafico(unittest.TestCase):
    def test_margens_da_nota(self):
        from analysis.grafico import nota_com_histerese
        nota = None
        for pontos, esperado in [(44,"RUIM"), (45,"MÉDIO"), (74,"MÉDIO"),
                                 (75,"BOM"), (65,"BOM"), (64,"MÉDIO"),
                                 (35,"MÉDIO"), (34,"RUIM"), (None,None)]:
            nota = nota_com_histerese(pontos, nota)
            self.assertEqual(nota, esperado)

    def test_histerese_respeita_mudanca_brusca(self):
        with patch("analysis.grafico._qualidade_regioes", return_value=3):
            for n, esperado in [(0,"RUIM"), (9,"RUIM"), (10,"MÉDIO"),
                                (19,"MÉDIO"), (20,"BOM")]:
                self.assertEqual(classificar_grafico(self.sequencia(30+n), anterior="BOM"), esperado)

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
    def test_selecao_conjunta_de_contexto_candle_e_entrada(self):
        from tkinter import ttk
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        painel = Painel(raiz, Mock(monitores=[]))
        painel.abrir_testes()
        caixa = painel.config_testes
        caixa.withdraw()
        abas = next(w for w in caixa.winfo_children() if isinstance(w, ttk.Notebook))
        botoes = {b["text"]: b for linha in caixa.winfo_children()
                  for b in linha.winfo_children() if isinstance(b, tk.Button)}
        filtros = {b["text"]: b for aba in abas.winfo_children()
                   for coluna in aba.winfo_children() for b in coluna.winfo_children()
                   if isinstance(b, tk.Checkbutton)}
        def marcados():
            return {k for k, b in filtros.items() if b.getboolean(b.getvar(b["variable"]))}

        self.assertNotIn("Só entradas", botoes)
        for indice in range(len(abas.tabs())):
            abas.select(indice)
            botoes["Selecionar todos"].invoke()
            self.assertEqual(marcados(), {nome for nome, opcao in filtros.items()
                                         if abas.index(opcao.master.master) <= indice})
            botoes["Limpar aba"].invoke()
            self.assertEqual(marcados(), {nome for nome, opcao in filtros.items()
                                         if abas.index(opcao.master.master) < indice})
            botoes["Selecionar todos"].invoke()
        botoes["Limpar filtros"].invoke()
        abas.select(0)
        conjunto = {"BOM", "ALTA", "SUPORTE", "Martelo", "COMPRA"}
        for valor in conjunto:
            self.assertEqual(str(filtros[valor].master.master), abas.select())
            filtros[valor].invoke()
        self.assertEqual(marcados(), conjunto)
        botoes["Limpar filtros"].invoke()
        self.assertFalse(marcados())
        for valor in conjunto - {"COMPRA"}:
            filtros[valor].invoke()
        abas.select(1)
        filtros["Verde"].invoke()
        botoes["Iniciar nova sessão"].invoke()
        self.assertEqual(painel.testes.filtros, {"Gráfico": {"BOM"}, "Tendência": {"ALTA"},
                         "Região": {"SUPORTE"}, "Candle": {"Martelo"}, "Cor": {"Verde"}})

    def test_exaustao_e_reacao_nao_enfraquecem_regiao(self):
        from analysis.regiao import Regiao
        from test_movimento import chegada
        painel = Painel.__new__(Painel)
        painel.estrutura = Mock(forca="Forte")
        painel.transformacao_m1 = (0, 2, 30)
        for tipo, tendencia, sentido in (("SUPORTE","BAIXA",1), ("RESISTÊNCIA","ALTA",-1)):
            painel.tendencia = tendencia
            for passos, esperado in (([5]*6+[36],"Exaustão"), ([15]*6+[-12],None)):
                velas = chegada(passos, sentido)
                painel.quadro_anterior = velas
                painel.regiao = Regiao(tipo, 2*velas[-1].fechamento+30, 0)
                self.assertEqual(painel.fluxo_atual(), esperado)
                self.assertEqual(painel.texto_aviso_regiao(), "Cautela")

    def test_chegada_forte_preserva_regiao(self):
        from analysis.movimento import analisar_estrutura
        from analysis.regiao import Regiao

        for tipo, tendencia, passo in (("SUPORTE", "BAIXA", 10),
                                       ("RESISTÊNCIA", "ALTA", -10)):
            painel = Painel.__new__(Painel)
            painel.tendencia = tendencia
            painel.transformacao_m1 = (0, 2, 30)
            velas = []
            for i in range(30):
                fim = 400 + (i-29)*passo
                velas.append(Candle((i*12, min(fim, fim-passo)-2, 10, 15),
                                    fim, 11, passo < 0))
            painel.quadro_anterior = velas
            painel.estrutura = analisar_estrutura(velas)
            regiao = painel.regiao = Regiao(tipo, 830, 0)
            self.assertEqual(painel.texto_aviso_regiao(), "Região enfraquecida")
            self.assertIs(painel.regiao, regiao)
            painel.regiao = Regiao(tipo, 830-100*(passo//10), 0)
            self.assertEqual(painel.texto_aviso_regiao(), "Cautela")
            painel.regiao = regiao
            painel.estrutura = Mock(forca="Moderado")
            self.assertEqual(painel.texto_aviso_regiao(), "Cautela")
            painel.estrutura = analisar_estrutura(velas)
            painel.regiao = Regiao("LTA", 830, 0)
            self.assertEqual(painel.texto_aviso_regiao(), "")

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
        direcao = self.enterContext(patch("interface.classificar_tendencia"))
        for nota, cor, liberar in (("BOM", "#45e2b1", True), ("MÉDIO", "#ffda52", True),
                                    ("RUIM", "#ff6464", False), (None, "#b9c9db", False)):
            classificar.return_value = nota
            direcao.reset_mock()
            direcao.return_value = "ALTA" if nota == "BOM" else None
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
            self.assertEqual(direcao.called, liberar)
            self.assertEqual(painel.nota_tendencia.cget("text"),
                             ("ALTA" if nota == "BOM" else "SEM DADOS") if liberar else "—")
            self.assertEqual(zonas.called, nota == "BOM")
            self.assertEqual(pivos.called, nota == "BOM")
            self.assertFalse(painel.abertura.atualizar.call_args.kwargs["avaliar_sinal"])
            self.assertIsNone(painel.leitura)
            if nota == "BOM":
                for direcao_visual in ("ALTA", "BAIXA"):
                    painel.tendencia = direcao_visual
                    painel.atualizar_previa()
                    self.assertEqual(painel.nota_tendencia.cget("text"), direcao_visual)
                    self.assertEqual(painel.nota_tendencia.cget("fg"), "#45e2b1")
                for tendencia, tipo, cautela in (
                    ("BAIXA", "SUPORTE", True), ("ALTA", "SUPORTE", False),
                    ("ALTA", "RESISTÊNCIA", True), ("LATERAL", "RESISTÊNCIA", False),
                    ("BAIXA", "LTB", False), ("ALTA", "LTA", False),
                    ("BAIXA", "SUPORTE", True), ("BAIXA", None, False),
                ):
                    painel.tendencia = tendencia
                    painel.regiao = Regiao(tipo, 70, 0) if tipo else None
                    painel.atualizar_previa()
                    self.assertEqual(painel.nota_regiao.cget("text"), tipo or "—")
                    self.assertEqual(bool(painel.aviso_regiao.winfo_manager()), cautela)
                    if cautela:
                        self.assertEqual(painel.aviso_regiao.cget("text"), "Cautela")
                        self.assertEqual(painel.aviso_regiao.cget("fg"), "#ffda52")
                painel.regiao = Regiao("SUPORTE", 70, 0)
                with patch.object(painel, "fluxo_atual", return_value="Fluxo aumentando"):
                    painel.atualizar_previa()
                    self.assertEqual(painel.fluxo_regiao.cget("text"), "Fluxo aumentando")
                    self.assertEqual(painel.aviso_regiao.cget("text"), "Região enfraquecida")
                    self.assertEqual(painel.fluxo_regiao.winfo_manager(), "pack")
                painel.regiao = None
                painel.atualizar_previa()
                self.assertFalse(painel.fluxo_regiao.winfo_manager())
        painel.parar()

    def test_quadros_e_filtros_param_na_etapa_ausente(self):
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        painel = Painel(raiz, Mock(monitores=[], ultimo_frame=np.zeros((480,640,4), np.uint8)))
        painel.area = None
        painel.leituras = []
        painel.ativo = (480, 90, 12)
        painel.quadro_anterior = [Candle((16*i, 90, 12, 20), 92, 5, True) for i in range(30)]
        painel.qualidade, painel.tendencia = "BOM", "ALTA"
        painel.regiao = Regiao("SUPORTE", 100, 0)
        painel.entrada = "COMPRA"
        painel.leitura = Leitura(Padrao("Martelo", 1, "COMPRA"), painel.regiao)
        painel.sugestoes = {"Candle": "Martelo"}
        painel.abrir_previa()
        painel.previa.withdraw()

        def visiveis():
            painel.atualizar_previa()
            return [nome for nome, bloco in painel.quadros.items() if bloco.winfo_manager()]

        etapas = ["Gráfico", "Tendência", "Região", "Candle fechado", "Entrada", "IA local"]
        self.assertEqual(visiveis(), etapas)
        self.assertEqual(painel.dados_painel()["Entrada"], "COMPRA")
        painel.regiao = None
        self.assertEqual(visiveis(), etapas[:3])
        for chave in ("Candle", "Cor", "Qualidade", "Espaço", "Preenchimento", "Entrada"):
            self.assertIsNone(painel.dados_painel()[chave])
        painel.regiao = painel.leitura.regiao
        painel.leitura = Leitura()
        self.assertEqual(visiveis(), etapas[:4] + ["IA local"])
        self.assertIsNone(painel.dados_painel()["Entrada"])
        painel.tendencia = "INDEFINIDA"
        self.assertEqual(visiveis(), etapas[:2])
        painel.qualidade = "RUIM"
        self.assertEqual(visiveis(), etapas[:1])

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
                              if isinstance(w, tk.Button)], ["Ver marcações", "Treinamento", "Testes", "Parar"])
            self.assertIn(painel.zoom, raiz.pack_slaves())
            self.assertIsNotNone(painel.agendamento)
            painel.botao_parar.invoke()
            self.assertIsNone(painel.agendamento)
            self.assertIn(painel.opcoes, raiz.pack_slaves())
            self.assertNotIn(painel.zoom, raiz.pack_slaves())

class TestLote(unittest.TestCase):
    def test_avancar_pular_repetidos_e_erro(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        import coleta
        raiz = tk.Tk()
        raiz.withdraw()
        self.addCleanup(raiz.destroy)
        pasta = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch("coleta.BASE", pasta))
        self.enterContext(patch("interface.filedialog.askopenfilenames",
                                return_value=("a", "a", "invalido", "b", "c")))
        def ler(nome):
            if nome == "invalido":
                raise ValueError("Poucos candles")
            return np.full((40, 80, 3), ord(nome), np.uint8), dict(m1_confirmado=False, candles_px=[])
        self.enterContext(patch("coleta.importar", side_effect=ler))
        painel = Painel(raiz, Mock(monitores=[]))
        painel.abrir_treino()
        tela = painel.treino
        tela.withdraw()
        botoes = {b.cget("text"): b for linha in tela.winfo_children()
                  for b in linha.winfo_children() if isinstance(b, tk.Button)}
        botoes["Importar prints"].invoke()
        with patch.object(painel, "escolher_motivos", return_value=["excesso_pavios", "regioes_claras"]):
            botoes["Motivos (0)"].invoke()
        with patch("coleta.salvar", side_effect=OSError), patch("interface.messagebox.showwarning") as aviso:
            botoes["BOM"].invoke()
            aviso.assert_called_once()
        botoes["BOM"].invoke()
        tela.after(100, raiz.quit)
        raiz.mainloop()
        botoes["Pular"].invoke()
        botoes["MÉDIO"].invoke()
        self.assertEqual(coleta.contagem(), {"BOM": 1, "MEDIO": 1, "RUIM": 0})
        motivos = {nota: coleta.ler_motivos(chave) for _, chave, nota in coleta.listar()}
        self.assertEqual(motivos, {"BOM": ["excesso_pavios", "regioes_claras"], "MEDIO": []})
        self.assertEqual(str(botoes["BOM"]["state"]), "disabled")
        self.assertEqual(botoes["Importar prints"]["text"], "Importar prints")
