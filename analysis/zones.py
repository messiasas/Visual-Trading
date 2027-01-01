"""Zonas em pixels. O eixo Y cresce para baixo."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from statistics import median
from models.identificacao import IdentificadoresM1
from models.candle import Candle, OHLC
from analysis.pivos import identificar_pivos, tendencia_m1

from analysis.support_resistance import (
    cortes_repetidos,
    MIN_CANDLES, MIN_CONFIRMACOES, MIN_REGIAO, faixas_para_avaliar, toque_espacado,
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
    invertida: bool = False
    m15: bool = False
    forca: float = 0
    pendente: bool = False


def martelo_invertido(c):
    corpo = c.altura_corpo
    return not c.alta and corpo >= 2 and c.pavio_superior >= 2 * corpo and 0 <= c.pavio_inferior <= corpo


def martelo_verde(c):
    corpo = c.altura_corpo
    return c.alta and corpo >= 2 and c.pavio_inferior >= 2 * corpo and 0 <= c.pavio_superior <= corpo


def medir(zona, candles, largura):
    """Uma visita só termina após afastamento completo e fechamento distante."""
    visitando = False
    margem = max(1, round(largura * .35))
    ultimo = None
    violacoes = 0
    inicio_visita = 0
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
        violacoes = violacoes + 1 if excesso > margem else 0
        zona.pendente = violacoes == 1
        if violacoes >= 2:
            zona.rompida = True
            break
        if toca and excesso <= 0 and toque_espacado(i, ultimo):
            zona.contatos.append(x + w // 2)
            ultimo = i
            if not visitando:
                zona.reacoes.append(0)
                inicio_visita = i
                visitando = True
        if zona.reacoes and i - inicio_visita <= 4:
            zona.reacoes[-1] = max(zona.reacoes[-1], distancia)
        if distancia >= largura and (y > zona.base or y + h - 1 < zona.topo):
            visitando = False


def _bloco_m15(fechados, referencia):
    """Último quarto completo, na mesma imagem. Referência = (hora M1, centro X)."""
    if referencia is None or len(fechados) < 15:
        return ()
    hora, x = referencia
    n = 15 + hora.minute % 15
    centros = [centro(c) for c in fechados]
    intervalos = [b-a for a, b in zip(centros, centros[1:])]
    largura = median(c.caixa[2] for c in fechados)
    vizinhos = [d for d in intervalos if .9 * largura <= d <= 1.95 * largura]
    if len(vizinhos) < 14:
        return ()
    # Estimar o passo fracionário sem acumular o arredondamento de cada coluna.
    passo = sum(vizinhos) / len(vizinhos)
    bloco = []
    for c, cx in zip(fechados, centros):
        coluna = (x - cx) / passo
        if n-14 <= round(coluna) <= n:
            if abs(coluna - (n - len(bloco))) > .35:
                return ()
            bloco.append(c)
    if len(bloco) != 15:
        return ()
    return tuple(bloco)


def extremos_m15(fechados, referencia):
    bloco = _bloco_m15(fechados, referencia)
    if not bloco:
        return ()
    return min(c.maxima for c in bloco), max(c.minima for c in bloco)


@dataclass(frozen=True)
class QuartoM15:
    inicio: datetime
    fim: datetime
    ohlc: OHLC


def reconstruir_m15(fechados, referencia, escala):
    """OHLC do quarto anterior, sem combinar imagens de escalas ou ativos distintos."""
    if referencia is None or escala is None:
        return None
    hora, _ = referencia
    # No início do minuto, o relógio pode avançar antes da coluna visual.
    if hora.second < 2:
        return None
    bloco = _bloco_m15(fechados, referencia)
    if not bloco:
        return None
    precos = [escala.ohlc(c) for c in bloco]
    if any(p is None for p in precos):
        return None
    fim = hora.replace(minute=hora.minute // 15 * 15, second=0, microsecond=0)
    ohlc = OHLC(precos[0].abertura, max(p.maxima for p in precos),
                min(p.minima for p in precos), precos[-1].fechamento)
    return QuartoM15(fim - timedelta(minutes=15), fim, ohlc)


def selecionar_zonas(candidatas, fechados, referencia, *, respeitadas=None):
    amplitude = max(1, median(c.caixa[3] for c in fechados[-20:]))
    pivos = identificar_pivos(fechados)
    tendencia = tendencia_m1(fechados, pivos)
    extremos = extremos_m15(fechados, referencia)
    validas = []
    for z in candidatas:
        if z.rompida or z.pendente or len(z.contatos) < MIN_CONFIRMACOES:
            continue
        z.inicio = z.contatos[0]
        posteriores = (c for c in fechados if centro(c) >= z.inicio)
        if cortes_repetidos(posteriores, (z.topo + z.base)/2):
            continue
        estrutural = any(p.topo == z.resistencia and z.inicio <= centro(p.candle)
                         and z.topo <= p.y <= z.base for p in pivos)
        z.m15 = any(z.topo <= y <= z.base for y in extremos)
        favoravel = tendencia == ("baixa" if z.resistencia else "alta")
        # Reações rápidas e repetidas valem mais que muitos toques sem saída.
        reacoes = [r / amplitude for r in z.reacoes]
        forte = sum(r >= 1.5 for r in reacoes)
        distancia = max(0, z.topo-fechados[-1].fechamento, fechados[-1].fechamento-z.base)
        z.forca = (min(6, len(z.contatos)) * .35 + min(3, median(reacoes)) * 2
                   + min(2, forte) + estrutural + z.m15 + 2 * favoravel
                   - min(3, distancia / amplitude * .25))
        validas.append(z)
    if respeitadas is not None:
        respeitadas.extend(validas)
    escolhidas = []
    for z in sorted(validas, key=lambda z: (z.forca, z.contatos[-1]), reverse=True):
        if sum(a.resistencia == z.resistencia for a in escolhidas) >= 2:
            continue
        if any(max(z.topo-a.base, a.topo-z.base) < amplitude * .4 for a in escolhidas):
            continue
        escolhidas.append(z)
        if len(escolhidas) == 3:
            break
    return escolhidas


def _limites_corpos(fechados):
    """Piso ou teto com três contatos e pelo menos duas velas entre eles."""
    margem = max(1, round(.05 * median(c.caixa[3] for c in fechados[-30:])))
    for resistencia in (False, True):
        lado = -1 if resistencia else 1
        bordas = [c.topo_corpo if resistencia else c.base_corpo for c in fechados]
        niveis = {y+d for y in bordas for d in range(-margem, margem+1)}
        for nivel in sorted(niveis):
            indices = []
            for i, y in enumerate(bordas):
                if lado*(y-nivel) > margem:
                    indices.clear()
                elif abs(y-nivel) <= margem and (not indices or toque_espacado(i, indices[-1])):
                    indices.append(i)
            if len(indices) < MIN_CONFIRMACOES:
                continue
            pontos = [bordas[i] for i in indices]
            central = max(max(pontos)-margem, min(min(pontos)+margem, round(median(pontos))))
            if central != nivel:
                continue
            contatos = [int(centro(fechados[i])) for i in indices]
            reacoes = [max(lado*(nivel-c.fechamento) for c in fechados[i:i+5])
                       for i in indices]
            fim = fechados[-1].caixa[0] + fechados[-1].caixa[2] - 1
            yield Zona(resistencia, contatos[0], fim, nivel-margem, nivel+margem,
                       contatos, reacoes)


def confirmada_por_corpos(zona, anteriores):
    """Confere a origem de uma faixa rompida usando só velas anteriores à quebra."""
    return any(f.resistencia == zona.resistencia
               and f.topo <= zona.base and f.base >= zona.topo
               for f in _limites_corpos(anteriores))


def zonas(fechados, *, reservados=1, referencia=None, rompidas=None, respeitadas=None,
          por_corpos=False):
    if len(fechados) + reservados < MIN_CANDLES:
        return []
    if por_corpos:
        trecho = fechados[-60:]
        return selecionar_zonas(_limites_corpos(trecho), trecho, referencia,
                                respeitadas=respeitadas)
    largura = median(c.caixa[2] for c in fechados)
    resultado = []
    for faixa in faixas_para_avaliar(fechados):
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
            zona = Zona(resistencia, faixa.inicio, faixa.fim, topo, base, [], [])
            medir(zona, fechados, largura)
            if len(zona.contatos) < MIN_CONFIRMACOES:
                continue
            if zona.rompida:
                if rompidas is not None:
                    rompidas.append(zona)
                # Não reiniciar a contagem de cortes ao inverter o papel do nível.
                desde_origem = (c for c in fechados if centro(c) >= zona.contatos[0])
                if cortes_repetidos(desde_origem, (topo + base)/2):
                    continue
                retorno = [c for c in fechados if c.caixa[0] > zona.fim]
                if len(retorno) < MIN_REGIAO:
                    continue
                zona = Zona(not resistencia, retorno[0].caixa[0], zona.fim,
                            topo, base, [], [], invertida=True)
                medir(zona, retorno, largura)
            resultado.append(zona)
    return selecionar_zonas(resultado, fechados, referencia, respeitadas=respeitadas)


def sinal_call(fechados, referencia=None):
    """O candle de sinal não pode criar seu próprio suporte."""
    if len(fechados) < MIN_CANDLES - 1 or not martelo_invertido(fechados[-1]):
        return False
    sinal = fechados[-1]
    margem = max(1, round(sinal.caixa[2] * .35))
    return any(not z.resistencia and not z.rompida and z.topo <= sinal.fechamento <= z.base + margem
               for z in zonas(fechados[:-1], reservados=2, referencia=referencia))


def sinal_put(fechados, referencia=None):
    """A resistência precisa existir antes do martelo verde."""
    if len(fechados) < MIN_CANDLES - 1 or not martelo_verde(fechados[-1]):
        return False
    sinal = fechados[-1]
    margem = max(1, round(sinal.caixa[2] * .35))
    return any(z.resistencia and not z.rompida and z.topo - margem <= sinal.fechamento <= z.base
               for z in zonas(fechados[:-1], reservados=2, referencia=referencia))


def centro(c):
    return c.caixa[0] + c.caixa[2] / 2


def _coincidencias(antes, depois, passo, dx):
    """Conta velas preservadas após translação horizontal e ajuste vertical."""
    pares = []
    j = 0
    for c in antes:
        alvo = centro(c) + dx
        while j < len(depois) and centro(depois[j]) < alvo - passo * .25:
            j += 1
        if j < len(depois) and abs(centro(depois[j]) - alvo) <= passo * .25:
            pares.append((c, depois[j]))
            j += 1
    if len(pares) < max(6, len(antes) * .5):
        return 0
    fator = median(b.caixa[3] / a.caixa[3] for a, b in pares)
    deslocamento = median(b.fechamento - fator * a.fechamento for a, b in pares)
    margem = max(5, passo * .6)
    iguais = sum(a.alta == b.alta and
                 abs(b.fechamento - fator * a.fechamento - deslocamento) <= margem and
                 abs(b.caixa[3] - fator * a.caixa[3]) <= margem
                 for a, b in pares)
    return iguais if iguais >= len(pares) * .7 else 0


def _mesmo_grafico(antes, depois, passo):
    # Um zoom discreto pode mudar o espaçamento sem alterar a largura arredondada.
    anterior = median(centro(b) - centro(a) for a, b in zip(antes, antes[1:]))
    if abs(anterior - passo) > max(1, passo * .1):
        return False
    fixas = _coincidencias(antes, depois, passo, 0)
    if not fixas:
        return False
    # Se as velas antigas acompanharam o marcador, houve arraste.
    movidas = _coincidencias(antes, depois, passo, passo)
    return fixas > movidas or (fixas == movidas and len(depois) > len(antes))


class AberturaM1:
    """Registra a virada visual mesmo quando não há um sinal de operação."""
    def __init__(self):
        self.anterior = None
        self.ultima_virada = None
        self._origem_relogio = None
        self.bloqueio = None
        self.total = 0
        self.ids = IdentificadoresM1()
        self.ultimo_fechado = None
        self.historico: dict[str, Candle] = {}
        self.pendente = None

    @property
    def confirmados(self):
        return len(self.historico)

    @property
    def id_atual(self):
        return self.ids.id_coluna(self.total)

    def sincronizar_inicio(self, horario):
        """Corrige apenas a referência inicial, sem criar virada nem redatar histórico."""
        if self.total == 0 and self.ids.abertura_atual is not None:
            self.ids.abertura_atual = horario.replace(second=0, microsecond=0)

    def _registrar_fechamento(self, fechados, escala):
        candle = fechados[-1].normalizar(fechados[-21:-1])
        candle = candle._replace(ohlc=escala.ohlc(candle) if escala else None)
        fechado = self.ids.identificar(candle, self.total - 1, self.total)
        self.ultimo_fechado = self.historico.setdefault(fechado.identificador, fechado)

    def _recuperar(self, x, w, fechados, agora, escala):
        """Recuperações tardias servem só para observação, sem emitir sinais."""
        if self.pendente is None:
            return
        alvo, novo, largura, passo, referencia = self.pendente
        if (agora - self.ultima_virada > 2 or abs(w - largura) > largura * .15
                or abs(x - novo) > passo * .3):
            self.pendente = None
        elif abs(centro(fechados[-1]) - alvo) <= passo * .3:
            if _mesmo_grafico(referencia, fechados, passo):
                self._registrar_fechamento(fechados, escala)
            self.pendente = None

    def atualizar(self, ativo, fechados, agora, horario=None, *, escala=None, avaliar_sinal=True,
                  leitura=None):
        self.bloqueio = None
        if not ativo:
            return False
        # O horário data a captura. Só o avanço visual confirma o fechamento.
        if horario is None:
            # Reproduções podem avançar o tempo sem aguardar um minuto real.
            if self._origem_relogio is None:
                self._origem_relogio = (datetime.now().astimezone(), agora)
            base, instante_base = self._origem_relogio
            horario = base + timedelta(seconds=agora - instante_base)
        if self.ids.abertura_atual is None:
            self.ids.abertura_atual = horario.replace(second=0, microsecond=0)
        if len(fechados) < 8:
            return False
        x, _, w = ativo
        self._recuperar(x, w, fechados, agora, escala)
        anterior = self.anterior
        self.anterior = x, w, agora, fechados
        if anterior is None:
            return False
        antigo, largura, instante, historico = anterior
        if agora - instante > 1.5 or abs(w - largura) > largura * .15:
            return False
        passo = median(centro(b) - centro(a) for a, b in zip(fechados, fechados[1:]))
        if passo <= 0 or not .65 * passo <= x - antigo <= 1.35 * passo:
            return False
        if self.ultima_virada is not None and agora - self.ultima_virada < 55:
            return False
        # Reservar no máximo uma virada por minuto, inclusive se a leitura
        # estiver pendente. Barrar repetições antes de avançar o ID ou sinalizar.
        minuto = (horario + timedelta(seconds=30)).replace(second=0, microsecond=0)
        if self.ultima_virada is not None and minuto <= self.ids.abertura_atual:
            return False
        if not _mesmo_grafico(historico, fechados, passo):
            return False
        self.ultima_virada = agora
        self.ids.abertura_atual = minuto
        self.total += 1
        self.ultimo_fechado = None
        # Se o detector perdeu a vela recém-fechada, não usar uma vela antiga.
        if abs(centro(fechados[-1]) - antigo) > passo * .3:
            self.pendente = antigo, x, w, passo, historico
            return False
        self._registrar_fechamento(fechados, escala)
        if not avaliar_sinal:
            return False
        ref = (minuto - timedelta(minutes=1), centro(fechados[-1]))
        if leitura is not None:
            candidato = leitura.candidato
        else:
            candidato = "CALL" if sinal_call(fechados, ref) else "PUT" if sinal_put(fechados, ref) else None
        if candidato:
            contexto = tendencia_m1(fechados, identificar_pivos(fechados))
            if candidato == {"alta": "CALL", "baixa": "PUT"}.get(contexto):
                return candidato
            self.bloqueio = f"WAIT · {candidato} bloqueado\nM1 · {contexto}"
        return False
