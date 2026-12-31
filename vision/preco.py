"""Leitura experimental da etiqueta laranja da IQ Option Desktop."""
from pathlib import Path

import cv2 as cv
import numpy as np


def _modelos():
    # Máscaras binárias de algarismos pequenos e grandes da gravação de 30/12.
    for linha in Path(__file__).with_name("digitos.txt").read_text().splitlines():
        numero, *linhas = linha.split()
        yield numero, np.array([list(row) for row in linhas], dtype=np.uint8)


MODELOS = tuple(_modelos())


def _digito(imagem):
    erros = {}
    h, w = imagem.shape
    for numero, modelo in MODELOS:
        if abs(h - len(modelo)) > 1 or abs(w - modelo.shape[1]) > 1:
            continue
        ajustado = cv.resize(modelo.astype(np.float32), (w, h), interpolation=cv.INTER_LINEAR)
        erros[numero] = np.abs(imagem - ajustado).mean()
    if not erros:
        return None
    melhor = min(erros, key=erros.get)
    erro = erros.pop(melhor)
    if erro > .21 or min(erros.values(), default=1) - erro < .045:
        return None
    return melhor


def _ler_texto(etiqueta):
    mascara = (etiqueta[:, :, 1] > 145).astype(np.uint8)
    limites = np.flatnonzero(np.diff(np.r_[0, mascara.any(axis=0), 0]))
    if len(limites) != 16:
        return None
    texto = ''
    for i, (x, fim) in enumerate(limites.reshape(-1, 2)):
        bloco = mascara[:, x:fim]
        _, y, w, h = cv.boundingRect(bloco)
        if i == 1:
            if max(w, h) > 2 or y < len(bloco) / 2:
                return None
            texto += '.'
            continue
        numero = _digito(bloco[y:y+h])
        if numero is None:
            return None
        texto += numero
    return texto


def ler_preco(frame, area):
    """Retorna o texto X.XXXXXX ou None, sem reaproveitar o quadro anterior."""
    if not area:
        return None
    frame = np.asarray(frame)
    esquerda, topo, direita, base = area
    escala = esquerda / 76
    fim = direita + round(31 * escala)
    inicio = fim - round(90 * escala)
    if inicio < 0 or fim > frame.shape[1] or fim <= inicio or base <= topo:
        return None
    faixa = frame[topo:base, inicio:fim, :3]
    if not faixa.size:
        return None
    laranja = cv.inRange(cv.cvtColor(faixa, cv.COLOR_BGR2HSV), (3, 110, 90), (28, 255, 255))
    linhas = np.flatnonzero(np.count_nonzero(laranja, axis=1) > .65 * faixa.shape[1])
    if not linhas.size or not 26 * escala <= np.ptp(linhas) <= 35 * escala:
        return None
    centro = (int(linhas[0]) + int(linhas[-1]) + 1) // 2
    raio = round(16 * escala)
    if centro < raio or centro + raio > len(faixa):
        return None
    etiqueta = faixa[centro-raio:centro+raio]
    return _ler_texto(cv.resize(etiqueta, (90, 32)))
