from statistics import median
from typing import NamedTuple


MIN_CANDLES = 31
MIN_REGIAO = 11
MIN_CONFIRMACOES = 3
MIN_INTERMEDIARIOS = 2


def toque_espacado(indice, ultimo):
    return ultimo is None or indice - ultimo > MIN_INTERMEDIARIOS


class Faixa(NamedTuple):
    inicio: int
    fim: int
    resistencia: int | None
    suporte: int | None


def _ponto(c, superior):
    x, y, w, h = c.caixa
    borda = c.topo_corpo if superior else 1 - c.topo_corpo - c.altura_corpo
    ponta = y if superior else 1 - y - h
    fechamento = c.fechamento if superior else -c.fechamento
    return x, w, borda, fechamento, ponta if ponta < borda else None


def _toca(nivel, borda, fechamento, ponta):
    # No eixo espelhado, o pavio ocupa o intervalo entre a ponta e o corpo.
    return fechamento == nivel or (ponta is not None and ponta <= nivel < borda)


def toques(leituras, faixa, superior):
    nivel = faixa.resistencia if superior else faixa.suporte
    if nivel is None:
        return []
    pontos = []
    ultimo = None
    for i, item in enumerate(leituras[:-1]):
        x, w, borda, fechamento, ponta = _ponto(item, superior)
        if (faixa.inicio <= x <= faixa.fim and toque_espacado(i, ultimo)
                and _toca(nivel if superior else -nivel, borda, fechamento, ponta)):
            pontos.append(x + w // 2)
            ultimo = i
    return pontos


def _candidatas(fechados):
    passo = median(b.caixa[0] - a.caixa[0] for a, b in zip(fechados, fechados[1:]))
    largura = median(c.caixa[2] for c in fechados)
    tolerancia = max(1, round(largura * 0.35))
    alcance = 8 * max(largura, median(c.altura_corpo for c in fechados))
    for superior in (True, False):
        # Espelhar o eixo inferior permite avaliar os dois lados da mesma forma.
        pontos = []
        niveis = set()
        for c in fechados:
            x, w, borda, fechamento, ponta = _ponto(c, superior)
            if ponta is not None:
                niveis.add(ponta)
            niveis.add(fechamento)
            pontos.append((x, w, borda, fechamento, ponta))

        for nivel in sorted(niveis):
            inicio = contatos = desvios = exatos = corpos = 0
            ultimo = None
            for i, (x, w, borda, fechamento, ponta) in enumerate(pontos):
                if i and not 0.6 * passo <= x - pontos[i-1][0] <= 2.2 * passo:
                    inicio = i
                    contatos = desvios = exatos = corpos = 0
                    ultimo = None
                if borda < nivel - tolerancia or borda >= nivel + alcance:
                    inicio = i + 1
                    contatos = desvios = exatos = corpos = 0
                    ultimo = None
                    continue
                if borda < nivel:
                    desvios += 1
                elif toque_espacado(i, ultimo) and _toca(nivel, borda, fechamento, ponta):
                    ultimo = i
                    contatos += 1
                    corpos += int(fechamento == nivel)
                    exatos += int(fechamento == nivel or ponta == nivel)

                n = i - inicio + 1
                if n < MIN_REGIAO or contatos < MIN_CONFIRMACOES or not exatos:
                    continue
                if desvios and (contatos < 5 or 3 * desvios > contatos):
                    continue
                if i - ultimo > MIN_REGIAO:
                    continue
                forca = (contatos - desvios, -desvios, exatos, corpos, n)
                yield forca, Faixa(pontos[inicio][0], x + w - 1,
                                   nivel if superior else None, None if superior else -nivel)


def faixas_para_avaliar(fechados):
    """Preserva níveis concorrentes até comparar as reações de cada um."""
    distintas = {}
    for _, faixa in _candidatas(fechados):
        distintas[faixa.inicio, faixa.resistencia, faixa.suporte] = faixa
    return distintas.values()


def identificar_faixas(leituras, *, reservados=0):
    """Seleciona por número de contatos de cada lado, sem usar o candle em formação."""
    if len(leituras) + reservados < MIN_CANDLES:
        return []
    selecionadas = {True: [], False: []}
    faixas = {}
    fechados = leituras if reservados else leituras[:-1]
    for _, candidata in sorted(_candidatas(fechados), key=lambda par: par[0], reverse=True):
        lado = selecionadas[candidata.resistencia is not None]
        if any(candidata.fim >= f.inicio and candidata.inicio <= f.fim for f in lado):
            continue
        lado.append(candidata)
        chave = (candidata.inicio, candidata.fim)
        anterior = faixas.get(chave)
        if anterior is None:
            faixas[chave] = candidata
        else:
            faixas[chave] = Faixa(*chave, anterior.resistencia if anterior.resistencia is not None
                                  else candidata.resistencia, anterior.suporte if anterior.suporte is not None
                                  else candidata.suporte)
    return sorted(faixas.values())


def cortes_repetidos(candles, nivel):
    """O segundo corpo que corta o meio invalida a região, independentemente da cor."""
    cortou = False
    for c in candles:
        # Um pixel de folga para arredondamento das bordas na captura.
        if c.topo_corpo < nivel - 1 and c.base_corpo > nivel + 1:
            if cortou:
                return True
            cortou = True
    return False
