"""Calibração linear pelo eixo da IQ Option, restrita ao quadro atual."""
from dataclasses import dataclass, replace
from itertools import combinations

import numpy as np

from models.candle import Candle, OHLC
from vision.preco import _digito


@dataclass(frozen=True)
class Escala:
    origem: float
    por_pixel: float
    limites: tuple[int, int] | None = None

    def preco(self, y):
        return self.origem - y * self.por_pixel

    def ohlc(self, candle: Candle) -> OHLC | None:
        if not (candle.maxima <= candle.topo_corpo <= candle.base_corpo <= candle.minima):
            return None
        if self.limites:
            topo, base = self.limites
            if candle.maxima <= topo or candle.minima >= base - 1:
                return None  # Um pavio pode ter sido cortado pelo recorte.
        if self.por_pixel <= 0:
            return None
        return OHLC(self.preco(candle.abertura), self.preco(candle.maxima),
                    self.preco(candle.minima), self.preco(candle.fechamento))


def ajustar(marcas):
    """Exige três referências e maioria estrita com erro de até dois pixels."""
    grupos = set()
    for (y1, p1), (y2, p2) in combinations(marcas, 2):
        if y2 <= y1 or p1 <= p2:
            continue
        passo = (p1 - p2) / (y2 - y1)
        grupo = tuple((y, p) for y, p in marcas
                      if abs((p1 - p) / passo - (y - y1)) <= 2)
        if len(grupo) >= 3 and len(grupo) * 2 > len(marcas):
            grupos.add(grupo)
    if not grupos:
        return None
    maior = max(grupos, key=len)
    if sum(len(g) == len(maior) for g in grupos) != 1:
        return None
    ys, precos = zip(*maior)
    coef, origem = np.polyfit(ys, precos, 1)
    return Escala(float(origem), float(-coef))


def _rotulo(recorte):
    if recorte.max() > 110:
        return None
    mascara = (recorte > 40).astype(np.uint8)
    limites = np.flatnonzero(np.diff(np.r_[0, mascara.any(axis=0), 0]))
    if len(limites) != 8:
        return None
    texto = ''
    for i, (x, fim) in enumerate(limites.reshape(-1, 2)):
        bloco = mascara[:, x:fim]
        linhas = bloco.any(axis=1)
        if i == 1:
            if linhas.sum() > 2 or fim-x > 2 or linhas.argmax() < 7:
                return None
            texto += '.'
        else:
            numero = _digito(bloco[linhas])
            if numero is None:
                return None
            texto += numero
    return float(texto)


def calibrar(frame, area, preco=None):
    if not area:
        return None
    quadro = np.asarray(frame)
    esquerda, topo, direita, base = area
    # Geometria e contraste medidos no layout desktop de referência.
    if not 75 <= esquerda <= 77 or direita < 180 or direita+35 > quadro.shape[1]:
        return None
    faixa = quadro[topo:base, direita-179:direita-19, :3]
    if not faixa.size:
        return None
    perfil = np.median(faixa, axis=1)
    indices = np.flatnonzero(perfil[:, 1] > 36) + topo
    marcas = []
    for grupo in np.split(indices, np.flatnonzero(np.diff(indices) > 1)+1):
        if not 1 <= len(grupo) <= 3:
            continue
        y = round(grupo.mean())
        if y-6 < topo or y+7 > base:
            continue
        valor = _rotulo(quadro[y-6:y+7, direita+2:direita+35, 1])
        if valor is not None:
            marcas.append((y, valor))
    escala = ajustar(marcas)
    if escala and preco:
        b, g, r = perfil.T
        linha = np.flatnonzero((r-g > 45) & (g-b > 25))
        if not linha.size or np.ptp(linha) > 3:
            return None
        if abs(escala.preco(topo + linha.mean()) - float(preco)) > 2 * escala.por_pixel:
            return None
    return replace(escala, limites=(topo, base)) if escala else None
