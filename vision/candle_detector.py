"""Detecção inicial de candles preenchidos em imagens BGR ou BGRA."""

import cv2 as cv
import numpy as np

from models.candle import Candle

Leitura = Candle  # Compatibilidade com quem já importa Leitura.


def _candidatos(mascara, alta):
    contornos, _ = cv.findContours(mascara, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
    for contorno in contornos:
        x, y, w, h = cv.boundingRect(contorno)
        if not (3 <= w <= 100 and 4 <= h <= mascara.shape[0] * 0.8):
            continue
        if cv.arcLength(contorno, True) > 4 * (w + h):
            continue
        # Uma faixa preenchida e uma extensão fina central ajudam a excluir textos e botões.
        recorte = mascara[y:y+h, x:x+w]
        larguras = np.count_nonzero(recorte, axis=1)
        cheias = np.flatnonzero(larguras >= w * 0.85)
        if not cheias.size:
            continue
        primeiro, ultimo = cheias[0], cheias[-1]
        if cheias.size < 0.85 * (ultimo - primeiro + 1):
            continue
        centro = recorte[:, (w-1)//2:w//2+1]
        fino = (larguras <= max(2, w * 0.3)) & np.any(centro, axis=1)
        extensao = primeiro + h - ultimo - 1
        if extensao and np.count_nonzero(fino) < 0.75 * extensao:
            continue
        pavio = extensao >= 2
        fechamento = y + int(primeiro if alta else ultimo)
        yield Candle((x, y, w, h), fechamento, int(ultimo - primeiro + 1), alta), pavio


def detectar_candles(frame):
    """Retorna caixas (x, y, largura, altura) relativas ao monitor."""
    return [item.caixa for item in ler_candles(frame)]


def remover_sobreposicoes(candles: list[Candle]) -> list[Candle]:
    """Consolida contornos da mesma coluna antes de contar candles e toques."""
    if len(candles) < 2:
        return candles
    largura = float(np.median([c.caixa[2] for c in candles]))
    unicos = []
    for c in candles:
        x, _, w, h = c.caixa
        if unicos:
            anterior = unicos[-1]
            a, _, aw, ah = anterior.caixa
            if abs((x + w / 2) - (a + aw / 2)) < min(w, aw) * .5:
                # O marcador de preço pode gerar um segundo contorno pequeno.
                if (abs(w - largura), -h) < (abs(aw - largura), -ah):
                    unicos[-1] = c
                continue
        unicos.append(c)
    return unicos


def ler_candles(frame) -> list[Candle]:
    hsv = cv.cvtColor(np.asarray(frame), cv.COLOR_BGR2HSV)
    verde = cv.inRange(hsv, (35, 65, 75), (95, 255, 255))
    vermelho = cv.inRange(hsv, (0, 65, 75), (10, 255, 255))
    vermelho |= cv.inRange(hsv, (165, 65, 75), (179, 255, 255))
    # Uma linha horizontal fina sobre o gráfico pode dividir um candle em dois.
    vertical = np.ones((3, 1), np.uint8)
    verde = cv.morphologyEx(verde, cv.MORPH_CLOSE, vertical)
    vermelho = cv.morphologyEx(vermelho, cv.MORPH_CLOSE, vertical)
    candidatos = [*_candidatos(verde, True), *_candidatos(vermelho, False)]
    leituras = {item.caixa: item for item, _ in candidatos}
    itens = sorted((item.caixa, pavio) for item, pavio in candidatos)
    # Procurar trios regulares. Um candle sem pavio pode ser confirmado pelos vizinhos.
    encontrados = set()
    for i, (caixa, pavio) in enumerate(itens):
        x, y, w, h = caixa
        vizinhos = []
        for j in range(i + 1, len(itens)):
            outra, fino = itens[j]
            a, b, largura, altura = outra
            if a - x > 5 * w + 6:
                break
            if abs(largura - w) > max(1, w * 0.25):
                continue
            distancia = a - x + (largura - w) / 2
            if distancia >= w - 1:
                vizinhos.append((distancia, outra, fino))
        for passo, meio, fino in vizinhos:
            if passo > 2.5 * w + 2:
                continue
            _, my, _, mh = meio
            if max(y, my) - min(y + h, my + mh) > 2 * w:
                continue
            for distancia, fim, fino_fim in vizinhos:
                if distancia <= passo or abs(distancia - 2 * passo) > max(1, passo * 0.12):
                    continue
                _, fy, _, fh = fim
                if max(fy, my) - min(fy + fh, my + mh) > 2 * w:
                    continue
                if np.count_nonzero((pavio, fino, fino_fim)) >= 2:
                    encontrados.update((caixa, meio, fim))
    return remover_sobreposicoes([leituras[caixa] for caixa in sorted(encontrados)])
