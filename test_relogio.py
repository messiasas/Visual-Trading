import unittest
from datetime import datetime, time, timedelta, timezone

import numpy as np

from analysis.zones import AberturaM1
from vision.relogio import Relogio, _MODELOS, ler_hora


class TestRelogio(unittest.TestCase):
    def setUp(self):
        self.local = datetime(2027, 1, 1, 0, 0, 5, tzinfo=timezone(timedelta(hours=-3)))
        self.relogio = Relogio()

    def quadro(self, numeros):
        frame = np.zeros((100, 320, 4), np.uint8)
        bloco = frame[-21:-12, -150:-98, 1]
        for x, numero in zip((3, 10, 20, 27, 37, 44), numeros):
            bloco[:, x:x+6] = _MODELOS[int(numero)]
        for x in (17, 34):
            bloco[[2, 8], x] = 210
        return frame

    def test_hora_e_separadores(self):
        frame = self.quadro('214755')
        self.assertEqual(ler_hora(frame), time(21, 47, 55))
        self.assertEqual(ler_hora(frame[:, :, :3]), time(21, 47, 55))
        frame[-21:-12, -133, :] = 0
        self.assertIsNone(ler_hora(frame))
        self.assertIsNone(ler_hora(self.quadro('246060')))

    def ler(self, t, hora):
        return self.relogio.atualizar(self.local + timedelta(seconds=t), t, hora)

    def test_sincronia_e_meia_noite(self):
        self.assertEqual(self.ler(0, time(23, 59, 57)), self.local)
        self.ler(.2, time(23, 59, 57))
        self.ler(1, time(23, 59, 58))
        self.assertEqual(self.relogio.fonte, 'local')
        self.assertEqual(self.ler(2, time(23, 59, 59)), self.local - timedelta(seconds=6))
        self.assertEqual(self.ler(3, time()), self.local - timedelta(seconds=5))
        self.assertEqual(self.relogio.fonte, 'IQ Option')

    def test_perda_congelamento_e_retomada(self):
        for i in range(3):
            self.ler(i, time(0, 0, i))
        self.assertEqual(self.ler(3, time(12, 30)).time(), time(0, 0, 3))
        self.assertEqual(self.ler(4, time(0, 0, 2)).time(), time(0, 0, 4))
        self.assertEqual(self.ler(8, None).time(), time(0, 0, 8))
        self.assertEqual(self.relogio.fonte, 'estimada')
        for i in range(9, 12):
            self.ler(i, time(0, 0, i))
        self.assertEqual(self.relogio.fonte, 'IQ Option')

    def test_corrige_inicio_sem_gerar_virada(self):
        abertura = AberturaM1()
        abertura.atualizar((10, 10, 10), [], 0, self.local)
        abertura.sincronizar_inicio(self.local - timedelta(seconds=8))
        self.assertEqual(abertura.ids.abertura_atual.time(), time(23, 59))
        self.assertEqual(abertura.total, 0)
        self.assertEqual(abertura.confirmados, 0)
        abertura.total = 1
        abertura.sincronizar_inicio(self.local)
        self.assertEqual(abertura.ids.abertura_atual.time(), time(23, 59))
