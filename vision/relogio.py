"""Hora exibida no rodapé da IQ Option Desktop, com precisão de segundos."""
from datetime import time, timedelta
from pathlib import Path

import numpy as np


def _modelos():
    for linha in Path(__file__).with_name("digitos_relogio.txt").read_text().splitlines():
        _, *linhas = linha.split()
        yield [[int(c, 16) * 17 for c in row] for row in linhas]


# Intensidades em quatro bits, extraídas dos segundos 00 a 09 do rodapé.
_MODELOS = np.array(list(_modelos()), dtype=np.float32)


def ler_hora(frame):
    imagem = np.asarray(frame)
    if imagem.shape[0] < 25 or imagem.shape[1] < 155:
        return None
    faixa = imagem[-25:-8, -155:-93, 1]
    # Localizar os dois separadores HH:MM:SS. A janela admite pequenas
    # variações de posição entre a gravação e a captura direta.
    for y in (4, 3, 5, 2, 6):
        for x in (5, 4, 6, 3, 7, 2, 8, 1, 9, 0, 10):
            bloco = faixa[y:y+9, x:x+52]
            if min(bloco[2, 17], bloco[8, 17], bloco[2, 34], bloco[8, 34]) < 90:
                continue
            if max(bloco[4, 17], bloco[4, 34]) > 80:
                continue
            digitos = np.stack([bloco[:, i:i+6] for i in (3, 10, 20, 27, 37, 44)])
            erros = np.abs(digitos[:, None] - _MODELOS).mean(axis=(2, 3))
            melhores = np.sort(erros, axis=1)[:, :2]
            if melhores[:, 0].max() > 39 or np.diff(melhores, axis=1).min() < 6:
                continue
            h, m, s = erros.argmin(axis=1).reshape(3, 2) @ [10, 1]
            if h < 24 and m < 60 and s < 60:
                return time(int(h), int(m), int(s))
    return None


class Relogio:
    def __init__(self):
        self.referencia = None
        self.confirmacoes = 0
        self.fonte = "local"
        self.sincronizado = None

    def atualizar(self, local, instante, leitura):
        """Usa a data local mais próxima, assumindo o mesmo fuso da plataforma."""
        self.fonte = "local"
        if self.referencia and instante - self.referencia[1] > 3:
            self.referencia = None
            self.confirmacoes = 0
        if leitura is not None:
            horario = local.replace(hour=leitura.hour, minute=leitura.minute,
                                    second=leitura.second, microsecond=0)
            if horario - local > timedelta(hours=12):
                horario -= timedelta(days=1)
            elif local - horario > timedelta(hours=12):
                horario += timedelta(days=1)
            if self.referencia is None:
                self.referencia = horario, instante
            anterior, inicio = self.referencia
            salto = (horario - anterior).total_seconds()
            if 0 < salto <= 3 and abs(salto - (instante-inicio)) <= 1:
                self.confirmacoes += 1
                self.referencia = horario, instante
            if (self.confirmacoes >= 2 and horario == self.referencia[0]
                    and instante - self.referencia[1] < 1.5):
                self.fonte = "IQ Option"
                self.sincronizado = self.referencia
                return horario
        if self.sincronizado:
            anterior, inicio = self.sincronizado
            self.fonte = "estimada"
            return anterior + timedelta(seconds=int(instante-inicio))
        return local
