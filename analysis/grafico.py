"""Qualidade visual experimental, calibrada nos exemplos do usuário."""
from statistics import median
from analysis.movimento import analisar_estrutura, pernas_opostas
from analysis.zones import centro
from analysis.support_resistance import cortes_repetidos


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


def _avaliacoes(velas, altura, estrutura, extremos):
    """Nota de cada par de reações, sem criar marcações ou sinais."""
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
            fortes = []
            for j, anterior in testes:
                distancia = abs(pontas[i] - pontas[j]) / altura
                if i - j < 3 or distancia > .5:
                    continue
                limite = max(pontas[i], pontas[j]) + .15 * altura
                if max(fechamentos[j:i+1]) > limite:
                    continue
                nivel = lado * (pontas[i] + pontas[j]) / 2
                if cortes_repetidos(velas[j:], nivel):
                    continue
                reacao = min(anterior, afastamento)
                qualidade = 1
                if distancia <= .35 and reacao >= 1:
                    qualidade = 3 if reacao >= 1.5 else 2
                # Uma referência independente no mesmo teste reforça a horizontal.
                # A borda do canal e sua diagonal contam uma única vez.
                x = centro(velas[i])
                sigla = "LTA" if lado == 1 else "LTB"
                coincide = any(abs(y-nivel) <= .35*altura for y in extremos)
                if estrutura:
                    coincide |= any(l.tipo == sigla and l.contatos[0][0] <= x
                                    and abs(l.y(x)-nivel) <= .35*altura for l in estrutura.linhas)
                    canal = estrutura.canal
                    if canal and x >= canal.inicio:
                        borda = canal.inferior if lado == 1 else canal.superior
                        coincide |= abs(borda.y(x)-nivel) <= .35*altura
                peso = min(3, qualidade + int(coincide))
                if peso == 3 and (not fortes or j-fortes[-1] >= 3):
                    fortes.append(j)
                # Dois pares com o mesmo último teste e três visitas distintas.
                yield 4 if len(fortes) >= 2 else peso
            testes.append((i, afastamento))


def _qualidade_regioes(velas, altura, estrutura=None, extremos=()):
    return max(_avaliacoes(velas, altura, estrutura, extremos), default=0)


def nota_com_histerese(pontos, anterior=None):
    if pontos is None:
        return None
    if pontos >= (65 if anterior == "BOM" else 75):
        return "BOM"
    if pontos >= (35 if anterior in ("MÉDIO", "BOM") else 45):
        return "MÉDIO"
    return "RUIM"


def classificar_grafico(fechados, *, anterior=None, **opcoes):
    return nota_com_histerese(pontuar_grafico(fechados, **opcoes), anterior)


def pontuar_grafico(fechados, *, linhas=None, estrutura=None, extremos=()):
    fechados = fechados[-60:]
    if len(fechados) < JANELA_GRAFICO:
        return None
    posteriores = _apos_mudanca(fechados)
    if posteriores < MINIMO_MEDIO:
        return 0
    amostra = fechados[-JANELA_GRAFICO:]
    altura = median(c.caixa[3] for c in amostra)
    corpo = median(c.altura_corpo for c in amostra)
    regulares = sum(.5 * altura <= c.caixa[3] <= 1.5 * altura for c in amostra)
    corpos = sum(.5 * corpo <= c.altura_corpo <= 1.5 * corpo for c in amostra)
    curtos = sum(c.proporcao_corpo >= .6 for c in amostra)
    estrutura = estrutura or analisar_estrutura(fechados, linhas)
    linhas = estrutura.linhas
    horizontal = _qualidade_regioes(amostra, altura, estrutura, extremos)
    nivel = min(3, horizontal)
    horizontal_forte = nivel == 3
    if estrutura.canal and estrutura.canal.tipo in ("ALTA", "BAIXA"):
        nivel = 3
    if linhas:
        nivel = max(nivel, 3 if len(linhas[0].contatos) >= 4 else 2)
    # A região pesa mais que cada característica isolada das velas.
    criterios = 2 * nivel + (regulares >= 21) + (corpos >= 15) + (curtos >= 12)
    # 42 pontos de estrutura e 58 de regularidade. As faixas preservam
    # a calibração inicial e reservam margens para quedas pequenas.
    pontos = round(14*nivel + (20*regulares + 18*corpos + 20*curtos)/30)
    medio = max(45, min(74, pontos))
    if posteriores < MINIMO_BOM:
        medio = min(64, medio)
    uniformes = regulares >= 27 and corpos >= 21 and curtos >= 18
    # Comparar a soma dos corpos em janelas móveis reduz o peso de um doji isolado.
    blocos = [sum(c.altura_corpo for c in amostra[i:i+5]) for i in range(len(amostra)-4)]
    instavel = max(blocos) > 4 * min(blocos)
    if regulares < 18 or (instavel and not uniformes):
        destaque = horizontal == 4 or any(len(l.contatos) >= 4 for l in linhas)
        return min(64, medio) if destaque or (horizontal_forte and estrutura.organizada) else min(34, pontos)
    if estrutura.confusa and not uniformes and nivel < 2:
        return min(34, pontos)
    if criterios < 4 and not uniformes:
        if regulares >= 24 and pernas_opostas(amostra, altura):
            return medio
        if (estrutura.organizada and not estrutura.canal and estrutura.forca in ("Forte", "Moderado")
                and regulares >= 24 and corpos >= 15):
            return medio
        return min(44, pontos)
    if posteriores < MINIMO_BOM or (not uniformes and max(blocos) > 1.6 * median(blocos)):
        return medio
    if estrutura.forca == "Desacelerando" and nivel < 3 and not estrutura.canal:
        return medio
    if (nivel == 3 and curtos >= 12) or (nivel >= 2 and regulares >= 27 and curtos >= 15):
        return max(75, pontos)
    return medio
