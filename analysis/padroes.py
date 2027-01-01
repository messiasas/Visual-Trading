"""Reconhecimento visual em velas fechadas. Coordenadas Y crescem para baixo."""
from dataclasses import dataclass
from statistics import median


PADROES = ("Martelo", "Estrela cadente", "Engolfo de alta", "Engolfo de baixa",
           "Harami", "Doji", "Pião", "Estrela da manhã", "Estrela da tarde",
           "Martelo + pião", "Sem padrão")


@dataclass(frozen=True)
class Padrao:
    nome: str = "Sem padrão"
    tamanho: int = 1
    direcao: str | None = None


def forma(c):
    corpo = c.altura_corpo
    cima, baixo = c.pavio_superior, c.pavio_inferior
    if corpo <= max(1, .10*c.caixa[3]):
        return "Doji"
    if baixo >= 2*corpo and cima <= corpo:
        return "Martelo"
    if cima >= 2*corpo and baixo <= corpo:
        return "Estrela cadente"
    if c.proporcao_corpo <= .4 and min(cima, baixo) >= .5*corpo:
        return "Pião"
    return "Sem padrão"


def reconhecer(b):
    if len(b) < 4:
        return Padrao()
    a, p, c = b[-3:]
    simples = forma(c)
    direcao = "COMPRA" if c.alta else "VENDA"
    if simples == "Pião" and forma(p) == "Martelo" and a.fechamento < p.minima:
        return Padrao("Martelo + pião", 2, "COMPRA")
    h = median(v.caixa[3] for v in b[-30:])
    if (a.alta != c.alta and min(a.altura_corpo, c.altura_corpo) >= .5*h
            and p.altura_corpo <= .45*min(a.altura_corpo, c.altura_corpo)):
        meio = (a.abertura+a.fechamento)/2
        if c.alta and p.base_corpo >= a.fechamento and c.fechamento < meio:
            return Padrao("Estrela da manhã", 3, direcao)
        if not c.alta and p.topo_corpo <= a.fechamento and c.fechamento > meio:
            return Padrao("Estrela da tarde", 3, direcao)
    if (p.alta != c.alta and c.altura_corpo > p.altura_corpo >= 2
            and c.topo_corpo <= p.topo_corpo and c.base_corpo >= p.base_corpo):
        return Padrao("Engolfo de alta" if c.alta else "Engolfo de baixa", 2, direcao)
    if simples == "Martelo":
        return Padrao(simples, 1, "COMPRA")
    if simples == "Estrela cadente":
        return Padrao(simples, 1, "VENDA")
    if simples == "Doji":
        return Padrao(simples)
    if (p.altura_corpo >= .6*h and c.altura_corpo <= .6*p.altura_corpo
            and p.topo_corpo <= c.topo_corpo and c.base_corpo <= p.base_corpo):
        return Padrao("Harami", 2)
    return Padrao(simples)


def referencias(b):
    """Extremos históricos com reação já observada, sem incluir a vela de sinal."""
    pontos = []
    for i in range(3, len(b)-1):
        c = b[i]
        if reconhecer(b[max(0,i-6):i+1]).nome == "Sem padrão":
            continue
        entorno = b[i-2:i+2]
        if c.maxima == min(v.maxima for v in entorno) and b[i+1].fechamento > c.maxima:
            pontos.append(c.maxima)
        if c.minima == max(v.minima for v in entorno) and b[i+1].fechamento < c.minima:
            pontos.append(c.minima)
    return tuple(pontos)


def gap_medida(b):
    if len(b) < 3:
        return None
    deslocamento = b[-3].fechamento-b[-1].abertura
    h = median(c.caixa[3] for c in b[-30:])
    if abs(deslocamento) < .5*h:
        return None
    return "Alta" if deslocamento > 0 else "Baixa"


def impulso(b, nivel):
    if len(b) < 7:
        return None
    c = b[-1]
    h = median(v.caixa[3] for v in b[-30:])
    sem_pavio = c.pavio_inferior if c.alta else c.pavio_superior
    if c.proporcao_corpo < .65 or sem_pavio > 1 or c.altura_corpo < .7*h:
        return None
    if nivel is None:
        return "Força"
    if (abs(c.fechamento-nivel) <= .5*h and abs(c.abertura-nivel) > .5*h
            and c.altura_corpo >= 1.4*h
            and c.altura_corpo >= 2.5*median(v.altura_corpo for v in b[-7:-1])):
        return "Exaustão"
    if abs(c.abertura-nivel) <= .5*h and abs(c.fechamento-nivel) > .5*h:
        return "Impulsão"
    return "Força"
