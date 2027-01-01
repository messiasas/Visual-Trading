"""Área útil da IQ Option desktop maximizada, com orientação de zoom."""

from statistics import median

import cv2 as cv
import numpy as np

from vision.candle_detector import ler_candles


def localizar_preco(frame, area, largura):
    """Localiza o ponto luminoso junto ao preço, à esquerda do contador M1."""
    esquerda, topo, direita, base = area
    recorte = np.asarray(frame)[topo:base, esquerda:direita]
    h, w = recorte.shape[:2]
    hsv = cv.cvtColor(recorte, cv.COLOR_BGR2HSV)
    laranja = cv.inRange(hsv, (3, 90, 80), (29, 255, 255))
    # A linha contínua de preço fica entre o contador e a etiqueta à direita.
    trecho = laranja[:, int(w * .74):int(w * .91)]
    votos = np.count_nonzero(trecho, axis=1)
    y = int(votos.argmax())
    if votos[y] < trecho.shape[1] * .85:
        return None
    lacunas = np.flatnonzero(laranja[y, :int(w * .84)] == 0)
    if not lacunas.size:
        return None
    escala = esquerda / 94
    centro = round(lacunas[-1] + 1 - 65 * escala - .65 * largura)
    raio = max(4, round(5 * escala))
    if not (raio <= centro < w - raio and raio <= y < h - raio):
        return None
    vizinhanca = recorte[y-raio:y+raio+1, centro-raio:centro+raio+1, :3]
    b, g, r = cv.split(vizinhanca.astype(np.int16))
    verde = (g >= 165) & (g - r > 55) & (g - b > 55)
    vermelho = (r >= 205) & (r - g > 85) & (b >= 40)
    _, xs = np.nonzero(verde | vermelho)
    if xs.size < 3:
        return None
    return esquerda + centro - raio + int(median(xs.tolist())), topo + y


class RastreadorM1:
    def __init__(self):
        self.anterior = None

    def atualizar(self, frame, area, leituras):
        if not area or len(leituras) < 3:
            self.anterior = None
            return None
        largura = median(item.caixa[2] for item in leituras)
        ponto = localizar_preco(frame, area, largura)
        anterior = self.anterior
        self.anterior = (*ponto, largura) if ponto else None
        if not ponto or not anterior:
            return None
        x, y = ponto
        # Confirmar em duas capturas e readquirir a referência após salto ou zoom.
        if abs(x - anterior[0]) > max(4, largura * .55) or abs(largura - anterior[2]) > largura * .3:
            return None
        return x, y, largura


def localizar_grafico(frame):
    altura, largura = frame.shape[:2]
    hsv = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
    laranja = cv.inRange(hsv, (6, 170, 140), (23, 255, 255))
    contornos, _ = cv.findContours(laranja, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    for contorno in contornos:
        x, y, w, h = cv.boundingRect(contorno)
        # O botão ACIMA fornece a escala do painel lateral.
        if not (x > 0.8 * largura and 0.2 * altura < y < 0.6 * altura
                and 0.06 * altura < h < 0.22 * altura and 0.85 < w / h < 1.15
                and cv.contourArea(contorno) > 0.8 * w * h):
            continue
        vermelho = cv.inRange(hsv, (0, 50, 80), (10, 255, 255))
        vermelho |= cv.inRange(hsv, (166, 50, 80), (179, 255, 255))
        colunas = np.count_nonzero(vermelho, axis=0)
        # A linha de expiração confirma o layout. Ela não é o relógio do candle.
        if colunas[largura // 3:x].max() < altura * 0.42:
            continue
        return round(w * 0.7), round(h * 0.70), x - round(w * 0.36), altura - round(h * 1.12)
    return None


def analisar_monitor(frame):
    imagem = np.asarray(frame)
    area = localizar_grafico(imagem)
    if area is None:
        return None, ler_candles(imagem)
    x, y, direita, base = area
    leituras = []
    for item in ler_candles(imagem[y:base, x:direita]):
        a, b, w, h = item.caixa
        leituras.append(item._replace(caixa=(a+x, b+y, w, h), fechamento=item.fechamento+y))
    return area, leituras


def sequencia_visual(leituras):
    """Sem M1, reservar a última detecção e conferir a grade das 30 anteriores."""
    if len(leituras) < 31:
        return False
    amostra = leituras[-31:]
    passos = np.diff([c.caixa[0]+c.caixa[2]/2 for c in amostra])
    passo = median(passos)
    return passo > 0 and sum(abs(d-passo) <= .25*passo for d in passos) >= 27


def orientar_zoom(area, leituras) -> tuple[str, bool]:
    """Avalia apenas a largura visual dos corpos, sem bloquear a captura."""
    if area is None:
        return "Zoom indisponível\nGráfico não localizado", False
    if not leituras:
        return "Zoom indisponível\nSem candles detectados", False
    largura = median(c.caixa[2] for c in leituras)
    medida = f"{largura:g}".replace(".", ",")
    if 12 <= largura <= 13:
        return f"Zoom adequado · {medida} px", True
    ajuste = "Aumente" if largura < 12 else "Reduza"
    return f"{ajuste} o zoom · {medida} px\nAlvo de 12 a 13 px", False
