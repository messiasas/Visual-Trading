"""Extremos locais confirmados no quadro atual, com Y crescente para baixo."""
from statistics import median
from itertools import groupby
from typing import NamedTuple

from models.candle import Candle
from analysis.support_resistance import MIN_CANDLES


class Pivo(NamedTuple):
    candle: Candle
    topo: bool

    @property
    def y(self):
        return self.candle.maxima if self.topo else self.candle.minima


def identificar_pivos(fechados: list[Candle]) -> list[Pivo]:
    # O marcador M1 representa o candle ainda em formação.
    if len(fechados) + 1 < MIN_CANDLES:
        return []
    centros = [c.caixa[0] + c.caixa[2] / 2 for c in fechados]
    distancias = [b - a for a, b in zip(centros, centros[1:])]
    passo = median(distancias)
    if passo <= 0:
        return []
    resultado = []
    for topo in (True, False):
        # Quanto menor o valor, mais extremo o ponto naquela direção.
        valores = [c.maxima if topo else -c.minima for c in fechados]
        inicio = 0
        for fim, valor in enumerate(valores):
            if fim + 1 < len(valores) and valores[fim + 1] == valor:
                continue
            # Um patamar de extremos iguais recebe uma única marca na última vela.
            if (inicio >= 2 and fim + 2 < len(valores)
                    and valor < min(valores[inicio-2:inicio] + valores[fim+1:fim+3])
                    and all(.55 * passo <= d <= 1.45 * passo
                            for d in distancias[inicio-2:fim+2])):
                resultado.append(Pivo(fechados[fim], topo))
            inicio = fim + 1
    return sorted(resultado, key=lambda p: p.candle.caixa[0])


def ondas_confirmadas(fechados, pivos):
    # Uma estrutura distante não deve voltar a valer ao reduzir o zoom.
    limite = fechados[-30].caixa[0]
    ondas = []
    for _, grupo in groupby(pivos, key=lambda p: p.candle.caixa[0]):
        p = next(grupo)
        if p.candle.caixa[0] < limite:
            continue
        if next(grupo, None) is not None:
            # Não conhecemos a ordem dos dois extremos dentro desse minuto.
            ondas.clear()
        elif ondas and ondas[-1].topo == p.topo:
            if (p.y <= ondas[-1].y if p.topo else p.y >= ondas[-1].y):
                ondas[-1] = p
        else:
            ondas.append(p)
    return ondas


def tendencia_m1(fechados: list[Candle], pivos: list[Pivo]) -> str:
    """Usa somente extremos confirmados na escala do quadro atual."""
    if len(fechados) + 1 < MIN_CANDLES:
        return "dados insuficientes"
    ondas = ondas_confirmadas(fechados, pivos)
    if len(ondas) < 4:
        return "sem sequência confirmada"
    recentes = ondas[-4:]
    if recentes[-1].candle.caixa[0] < fechados[-11].caixa[0]:
        return "sem pivô recente"
    t1, t2 = [p for p in recentes if p.topo]
    f1, f2 = [p for p in recentes if not p.topo]
    # Tolerância visual proporcional à amplitude típica das velas.
    margem = max(1, median(c.caixa[3] for c in fechados[-20:]) * .1)
    dt, df = t1.y - t2.y, f1.y - f2.y
    if abs(dt) <= margem and abs(df) <= margem:
        return "lateral"
    if dt > margem and df > margem:
        if any(c.fechamento > f2.y for c in fechados if c.caixa[0] > f2.candle.caixa[0]):
            return "fundo rompido"
        return "alta"
    if dt < -margem and df < -margem:
        if any(c.fechamento < t2.y for c in fechados if c.caixa[0] > t2.candle.caixa[0]):
            return "topo rompido"
        return "baixa"
    return "estrutura indefinida"
