"""Leitura da última formação fechada para a abertura simulada seguinte."""
from dataclasses import dataclass
from statistics import median

from analysis.movimento import analisar_estrutura, fluxo_chegada
from analysis.padroes import Padrao, reconhecer, referencias
from analysis.regiao import Regiao, selecionar_regiao
from analysis.zones import centro, zonas


@dataclass(frozen=True)
class Leitura:
    padrao: Padrao = Padrao()
    regiao: Regiao | None = None
    preenchimento: str = "Sem toque"
    qualidade: str = "Aguardar"
    espaco: str = "Indefinido"
    fluxo: str | None = None
    candidato: str | None = None


def preenchimento(velas, regiao, h):
    margem = max(1, regiao.margem, .05*h)
    topo, base = regiao.y-margem, regiao.y+margem
    piso = regiao.tipo in ("SUPORTE", "LTA") or regiao.piso_rrc
    if any(c.fechamento > base if piso else c.fechamento < topo for c in velas):
        return "Rompimento"
    if any(c.base_corpo >= topo and c.topo_corpo <= base for c in velas):
        return "Corpo na faixa"
    if any(c.minima >= topo and c.maxima <= base for c in velas):
        return "Só pavio"
    return "Sem toque"


def avaliar(velas, padrao, regiao, tendencia, obstaculos, fluxo, abertura):
    sinal = velas[-padrao.tamanho:]
    c = sinal[-1]
    h = median(v.caixa[3] for v in velas[-30:])
    toque = preenchimento(sinal, regiao, h)
    compra = regiao.tipo in ("SUPORTE", "LTA") or regiao.piso_rrc
    lado = 1 if compra else -1
    direcao = "COMPRA" if compra else "VENDA"
    perto = any(0 <= lado*(abertura-y) < h and abs(regiao.y-y) > .2*h
                for y in obstaculos)
    espaco = "Obstáculo" if perto else "Livre"
    antes = velas[:-padrao.tamanho]
    chegou = lado*(sinal[0].abertura-antes[-3].abertura) > 0
    cor = c.alta == compra
    if padrao.nome == "Martelo + pião":
        cor = sinal[0].alta and c.fechamento <= sinal[0].fechamento
    favoravel = (padrao.direcao == direcao and cor and chegou
                 and toque == "Corpo na faixa" and c.altura_corpo <= 2*h)
    qualidade = "Favorável" if favoravel else "Aguardar"
    if toque == "Rompimento" or (padrao.direcao and padrao.direcao != direcao):
        qualidade = "Contrário"
    candidato = None
    if (favoravel and not perto and regiao.forca != "FRACA"
            and tendencia == ("ALTA" if compra else "BAIXA")
            and fluxo not in ("Forte", "Muito fluxo", "Fluxo aumentando")
            and abs(abertura-c.fechamento) <= .35*h):
        candidato = "CALL" if compra else "PUT"
    return Leitura(padrao, regiao, toque, qualidade, espaco, fluxo, candidato)


def estudar(velas, tendencia, abertura, *, incluir_rrc=True):
    padrao = reconhecer(velas)
    antes = velas[:-padrao.tamanho]
    if len(antes) < 30 or tendencia not in ("ALTA", "BAIXA", "LATERAL"):
        return Leitura(padrao)
    # A própria formação não pode criar a referência que deveria testar.
    estrutura = analisar_estrutura(antes)
    horizontais, rompidas = [], []
    zonas(antes, por_corpos=True, respeitadas=horizontais)
    if incluir_rrc:
        zonas(antes, rompidas=rompidas)
    chaves = referencias(antes)
    x = centro(velas[-1])
    sinal = velas[-padrao.tamanho:]
    preco = (max(c.base_corpo for c in sinal) if padrao.direcao == "COMPRA"
             else min(c.topo_corpo for c in sinal) if padrao.direcao == "VENDA"
             else velas[-1].fechamento)
    regiao = selecionar_regiao(antes, tendencia, horizontais, estrutura.linhas, rompidas,
                              x, preco, canal=estrutura.canal, chaves=chaves)
    if not regiao:
        return Leitura(padrao)
    h = median(c.caixa[3] for c in antes[-30:])
    niveis = list(chaves)
    niveis.extend((z.topo+z.base)/2 for z in horizontais)
    niveis.extend(l.y(x) for l in estrutura.linhas)
    if estrutura.canal:
        niveis.extend((estrutura.canal.meio(x), estrutura.canal.superior.y(x),
                       estrutura.canal.inferior.y(x)))
    tipo = "SUPORTE" if regiao.tipo in ("SUPORTE","LTA") or regiao.piso_rrc else "RESISTÊNCIA"
    fluxo = fluxo_chegada(antes, tipo, regiao.y, estrutura.forca)
    if abs(preco-regiao.y) > h+regiao.margem:
        return Leitura(padrao)
    return avaliar(velas, padrao, regiao, tendencia, niveis, fluxo, abertura)
