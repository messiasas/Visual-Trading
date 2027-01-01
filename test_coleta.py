import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json

import numpy as np
import cv2 as cv

from coleta import preparar, salvar, importar, CLASSES
from models.candle import Candle, OHLC


class TestColeta(unittest.TestCase):
    def setUp(self):
        self.frame = np.zeros((220, 1200, 4), np.uint8)
        self.velas = [Candle((20+15*i, 70, 12, 40), 75, 30, True) for i in range(65)]
        self.frame[70:110, 20:32, :3] = 123
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pasta = Path(self.tmp.name)

    def test_recorte_congelado_e_dados(self):
        foto, dados = preparar(self.frame, self.velas[:31])
        self.frame[:] = 0
        self.assertEqual(foto[40, 0].tolist(), [123]*3)
        self.assertEqual(foto.shape, (120, 447, 3))
        self.assertEqual(dados["candles_px"][0]["caixa"], (0, 40, 12, 40))
        self.assertEqual(dados["janelas"]["30"]["quantidade"], 30)
        self.assertFalse(dados["m1_confirmado"])
        self.assertIsNone(dados["candles_px"][0]["preco"])
        with self.assertRaises(ValueError):
            preparar(self.frame, self.velas[:30])

    def test_ativo_e_preco_no_quadro_original(self):
        class Eixo:
            def ohlc(self, c):
                return OHLC(c.abertura, c.maxima, c.minima, c.fechamento)
        foto, dados = preparar(self.frame, self.velas, (986, 85, 12), Eixo())
        self.assertEqual(len(dados["candles_px"]), 60)
        self.assertEqual(dados["candles_px"][0]["preco"]["maxima"], 70)
        self.assertEqual(foto.shape[1], 897)
        self.assertTrue(dados["m1_confirmado"])

    def test_salvar_tres_classes_e_impedir_repeticao(self):
        for i, classe in enumerate(CLASSES):
            self.frame[70, 20, 0] = i
            par = preparar(self.frame, self.velas[:31])
            destino = salvar(par, classe, self.pasta)
            d = json.loads((destino/"dados.json").read_text(encoding="utf8"))
            self.assertEqual(d["classe"], classe)
            png = cv.imdecode(np.frombuffer((destino/"grafico.png").read_bytes(), np.uint8), 1)
            np.testing.assert_array_equal(png, par[0])
            with self.assertRaises(ValueError):
                salvar(par, "RUIM", self.pasta)
        self.assertEqual(len(list(self.pasta.iterdir())), 3)

    def test_falha_na_escrita_nao_deixa_par_incompleto(self):
        par = preparar(self.frame, self.velas)
        with patch.object(Path, "write_text", side_effect=OSError), self.assertRaises(OSError):
            salvar(par, "BOM", self.pasta)
        self.assertFalse(list(self.pasta.iterdir()))

    def test_importacao(self):
        arquivo = self.pasta/"gráfico.png"
        for c in self.velas:
            x = c.caixa[0]
            self.frame[70:110, x+6, :3] = (82, 166, 83)
            self.frame[75:105, x:x+12, :3] = (82, 166, 83)
        arquivo.write_bytes(cv.imencode(".png", self.frame[:, :, :3])[1].tobytes())
        self.assertEqual(importar(arquivo)[1]["origem"], "arquivo")

    def test_revisao(self):
        import coleta
        self.enterContext(patch.object(coleta, "BASE", self.pasta / "graficos"))
        destino = salvar(preparar(self.frame, self.velas), "BOM")
        png = (destino / "grafico.png").read_bytes()
        antes = json.loads((destino / "dados.json").read_text(encoding="utf8"))
        coleta.reclassificar(destino.name, "MEDIO")
        depois = json.loads((destino / "dados.json").read_text(encoding="utf8"))
        self.assertEqual(depois, dict(antes, classe="MEDIO"))
        depois.pop("motivos")
        (destino / "dados.json").write_text(json.dumps(depois), encoding="utf8")
        self.assertEqual(coleta.ler_motivos(destino.name), [])
        coleta.reclassificar(destino.name, motivos=["transicao"])
        self.assertEqual(coleta.ler_motivos(destino.name), ["transicao"])
        with self.assertRaises(ValueError):
            coleta.reclassificar(destino.name, motivos=["erro"])
        coleta.reclassificar(destino.name, "MEDIO")
        self.assertEqual(coleta.ler_motivos(destino.name), ["transicao"])
        coleta.reclassificar(destino.name, motivos=[])
        self.assertEqual(coleta.ler_motivos(destino.name), [])
        self.assertEqual(coleta.contagem()["MEDIO"], 1)
        with self.assertRaises(ValueError):
            coleta.reclassificar(destino.name, "OUTRA")
        with self.assertRaises(ValueError):
            coleta.excluir("..")
        removido = coleta.excluir(destino.name)
        self.assertEqual(coleta.listar(), [])
        self.assertEqual((removido / "grafico.png").read_bytes(), png)
        self.assertTrue((removido / "dados.json").exists())
