"""Qualidade visual experimental, calibrada nos exemplos do usuário."""
from statistics import median


JANELA_GRAFICO = 30
FATOR_MUDANCA_BRUSCA = 4  # Hipótese experimental para uma vela extrema.
MINIMO_MEDIO = 10
MINIMO_BOM = 20


def _apos_mudanca(fechados):
    """Conta velas posteriores ao evento mais recente, nunca capturas ou minutos."""
    for posteriores in range(MINIMO_BOM):
        i = len(fechados) - 1 - posteriores
        # Usar só o contexto anterior à vela, até 29 vizinhas do mesmo quadro.
        anteriores = fechados[max(0, i - JANELA_GRAFICO + 1):i]
        referencia = median(c.caixa[3] for c in anteriores)
        if fechados[i].caixa[3] >= FATOR_MUDANCA_BRUSCA * referencia:
            return posteriores
    return MINIMO_BOM


def _qualidade_regioes(velas, altura):
    """Mede reações já observadas em dois testes separados da mesma região."""
    melhor = 0
    for lado in (1, -1):
        # Espelhar resistências para medir os dois lados da mesma forma.
        pontas = [c.minima if lado == 1 else -c.maxima for c in velas]
        fechamentos = [lado * c.fechamento for c in velas]
        testes = []
        for i in range(2, len(velas) - 2):
            entorno = pontas[i-2:i+3]
            if pontas[i] != max(entorno) or min(entorno) == pontas[i]:
                continue
            afastamento = (pontas[i] - min(fechamentos[i:i+3])) / altura
            if afastamento < .75:
                continue
            for j, anterior in testes:
                distancia = abs(pontas[i] - pontas[j]) / altura
                if i - j < 3 or distancia > .5:
                    continue
                limite = max(pontas[i], pontas[j]) + .15 * altura
                if max(fechamentos[j:i+1]) > limite:
                    continue
                reacao = min(anterior, afastamento)
                if distancia <= .35 and reacao >= 1.5:
                    return 3
                melhor = max(melhor, 2 if distancia <= .35 and reacao >= 1 else 1)
            testes.append((i, afastamento))
    return melhor


def classificar_grafico(fechados):
    if len(fechados) < JANELA_GRAFICO:
        return None
    posteriores = _apos_mudanca(fechados)
    if posteriores < MINIMO_MEDIO:
        return "RUIM"
    amostra = fechados[-JANELA_GRAFICO:]
    altura = median(c.caixa[3] for c in amostra)
    corpo = median(c.altura_corpo for c in amostra)
    regulares = sum(.5 * altura <= c.caixa[3] <= 1.5 * altura for c in amostra)
    corpos = sum(.5 * corpo <= c.altura_corpo <= 1.5 * corpo for c in amostra)
    curtos = sum(c.proporcao_corpo >= .6 for c in amostra)
    nivel = _qualidade_regioes(amostra, altura)
    # A região pesa mais que cada característica isolada das velas.
    pontos = 2 * nivel + (regulares >= 21) + (corpos >= 15) + (curtos >= 12)
    uniformes = regulares >= 27 and corpos >= 21 and curtos >= 18
    # Comparar a soma dos corpos em janelas móveis reduz o peso de um doji isolado.
    blocos = [sum(c.altura_corpo for c in amostra[i:i+5]) for i in range(len(amostra)-4)]
    instavel = max(blocos) > 4 * min(blocos)
    if regulares < 18 or (instavel and not uniformes) or (pontos < 4 and not uniformes):
        return "RUIM"
    if posteriores < MINIMO_BOM or (not uniformes and max(blocos) > 1.6 * median(blocos)):
        return "MÉDIO"
    if (nivel == 3 and curtos >= 12) or (nivel >= 2 and regulares >= 27 and curtos >= 15):
        return "BOM"
    return "MÉDIO"
