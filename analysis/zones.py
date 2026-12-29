"""Zonas em pixels. O eixo Y cresce para baixo."""
from dataclasses import dataclass
from statistics import median

from analysis.support_resistance import (
    MIN_CANDLES, MIN_CONFIRMACOES, MIN_REGIAO, identificar_faixas, toque_espacado,
)


@dataclass
class Zona:
    resistencia: bool
    inicio: int
    fim: int
    topo: int
    base: int
    contatos: list[int]
    reacoes: list[int]
    rompida: bool = False


def martelo_invertido(c):
    _, y, _, h = c.caixa
    corpo = c.altura_corpo
    superior = c.topo_corpo - y
    inferior = y + h - c.topo_corpo - corpo
    return not c.alta and corpo >= 2 and superior >= 2 * corpo and 0 <= inferior <= corpo


def martelo_verde(c):
    _, y, _, h = c.caixa
    corpo = c.altura_corpo
    superior = c.topo_corpo - y
    inferior = y + h - c.topo_corpo - corpo
    return c.alta and corpo >= 2 and inferior >= 2 * corpo and 0 <= superior <= corpo


def medir(zona, candles, largura):
    """Uma visita só termina após afastamento completo e fechamento distante."""
    visitando = False
    margem = max(1, round(largura * .35))
    ultimo = None
    for i, c in enumerate(candles):
        x, y, w, h = c.caixa
        if x < zona.inicio:
            continue
        zona.fim = x + w - 1
        if zona.resistencia:
            excesso = zona.topo - c.fechamento
            distancia = c.fechamento - zona.base
            toca = zona.topo <= c.fechamento <= zona.base or (
                y < c.topo_corpo and y <= zona.base and c.topo_corpo > zona.topo)
        else:
            excesso = c.fechamento - zona.base
            distancia = zona.topo - c.fechamento
            toca = zona.topo <= c.fechamento <= zona.base or (
                y + h > c.topo_corpo + c.altura_corpo and y + h - 1 >= zona.topo
                and c.topo_corpo + c.altura_corpo - 1 < zona.base)
        if excesso > margem:
            zona.rompida = True
            break
        if toca and excesso <= 0 and toque_espacado(i, ultimo):
            zona.contatos.append(x + w // 2)
            ultimo = i
            if not visitando:
                zona.reacoes.append(0)
                visitando = True
        if zona.reacoes:
            zona.reacoes[-1] = max(zona.reacoes[-1], distancia)
        if distancia >= largura and (y > zona.base or y + h - 1 < zona.topo):
            visitando = False


def zonas(fechados, *, reservados=1):
    if len(fechados) + reservados < MIN_CANDLES:
        return []
    largura = median(c.caixa[2] for c in fechados)
    resultado = []
    for faixa in identificar_faixas(fechados, reservados=reservados):
        grupo = [c for c in fechados if faixa.inicio <= c.caixa[0] <= faixa.fim]
        for resistencia, nivel in ((True, faixa.resistencia), (False, faixa.suporte)):
            if nivel is None:
                continue
            extremos = [c.caixa[1] if resistencia else c.caixa[1] + c.caixa[3] - 1
                        for c in grupo]
            proximos = [c.fechamento for c in grupo if abs(c.fechamento - nivel) <= largura]
            interno = min(proximos, key=lambda y: abs(y - nivel)) if proximos else nivel
            externo = min(extremos) if resistencia else max(extremos)
            # Não alargar a zona por causa de um pavio isolado muito distante.
            if abs(externo - interno) > 2 * largura:
                perto = [y for y in extremos if abs(y - interno) <= 2 * largura]
                externo = (min(perto) if resistencia else max(perto)) if perto else nivel
            topo, base = sorted((interno, externo))
            anterior = next((z for z in resultado if z.resistencia == resistencia
                             and not z.rompida and z.topo <= base and z.base >= topo), None)
            inicio = faixa.inicio
            if anterior:
                inicio = anterior.inicio
                topo, base = min(topo, anterior.topo), max(base, anterior.base)
                resultado.remove(anterior)
            zona = Zona(resistencia, inicio, faixa.fim, topo, base, [], [])
            medir(zona, fechados, largura)
            observados = sum(zona.inicio <= c.caixa[0] <= zona.fim for c in fechados)
            if len(zona.contatos) >= MIN_CONFIRMACOES and observados >= MIN_REGIAO:
                resultado.append(zona)
    return resultado


def sinal_call(fechados):
    """O candle de sinal não pode criar seu próprio suporte."""
    if len(fechados) < MIN_CANDLES - 1 or not martelo_invertido(fechados[-1]):
        return False
    sinal = fechados[-1]
    margem = max(1, round(sinal.caixa[2] * .35))
    return any(not z.resistencia and not z.rompida and z.topo <= sinal.fechamento <= z.base + margem
               for z in zonas(fechados[:-1], reservados=2))


def sinal_put(fechados):
    """A resistência precisa existir antes do martelo verde."""
    if len(fechados) < MIN_CANDLES - 1 or not martelo_verde(fechados[-1]):
        return False
    sinal = fechados[-1]
    margem = max(1, round(sinal.caixa[2] * .35))
    return any(z.resistencia and not z.rompida and z.topo - margem <= sinal.fechamento <= z.base
               for z in zonas(fechados[:-1], reservados=2))


def centro(c):
    return c.caixa[0] + c.caixa[2] / 2


class AberturaM1:
    """Detecta uma mudança de coluna sem emitir ordens ou repetir a indicação."""
    def __init__(self):
        self.anterior = None
        self.ultimo_sinal = None

    def atualizar(self, ativo, fechados, agora):
        if not ativo or len(fechados) < MIN_CANDLES - 2:
            return False
        x, _, w = ativo
        anterior = self.anterior
        self.anterior = x, w, agora, fechados[-1]
        if anterior is None or len(fechados) < MIN_CANDLES - 1:
            return False
        antigo, largura, instante, penultimo = anterior
        if agora - instante > 1.5 or abs(w - largura) > largura * .15:
            return False
        passo = median(centro(b) - centro(a) for a, b in zip(fechados, fechados[1:]))
        if not 0.65 * passo <= x - antigo <= 1.35 * passo:
            return False
        if abs(centro(fechados[-1]) - antigo) > passo * .3:
            return False
        # Um deslocamento de todo o gráfico não é uma nova abertura.
        if abs(centro(fechados[-2]) - centro(penultimo)) > passo * .3:
            return False
        if self.ultimo_sinal is not None and agora - self.ultimo_sinal < 55:
            return False
        if sinal_call(fechados):
            direcao = "CALL"
        elif sinal_put(fechados):
            direcao = "PUT"
        else:
            return False
        self.ultimo_sinal = agora
        return direcao
