"""Observação visual M1. Nenhuma comunicação com a plataforma."""
from dataclasses import dataclass
from statistics import median

from analysis.linhas import _margem_corpo
from analysis.movimento import fluxo_chegada
from analysis.pivos import identificar_pivos, tendencia_m1
from analysis.zones import centro


@dataclass(frozen=True)
class Marca:
    modalidade: str
    direcao: str
    preco: float
    segundo: float
    regiao: str
    fluxo: str


@dataclass(frozen=True)
class Contato:
    tipo: str
    direcao: str
    fluxo: str
    nivel: float
    margem: float
    fechamento_na_linha: bool
    externo: float | None

    def observar(self, preco, segundo, virada=False):
        if not 0 <= segundo < 29:
            return None
        lado = 1 if self.direcao == "COMPRA" else -1
        if (virada and segundo < 2 and self.fechamento_na_linha
                and abs(preco-self.nivel) <= self.margem):
            modo = "Abertura"
        elif (self.externo is not None and lado*(preco-self.nivel) > self.margem
              and lado*(preco-self.externo) >= -self.margem):
            modo = "Pavio"
        else:
            return None
        return Marca(modo, self.direcao, preco, segundo, self.tipo, self.fluxo)


def preparar(velas, tendencia, forca, linhas, horizontais, x):
    """Fixar a geometria no início de M1. Não utilizar máximas futuras."""
    if len(velas) < 30 or tendencia not in ("ALTA", "BAIXA"):
        return ()
    if tendencia_m1(velas, identificar_pivos(velas)) != tendencia.lower():
        return ()
    compra = tendencia == "ALTA"
    lado = 1 if compra else -1
    direcao = "COMPRA" if compra else "VENDA"
    tipo = "SUPORTE" if compra else "RESISTÊNCIA"
    h = median(c.caixa[3] for c in velas[-30:])
    margem = _margem_corpo(h)
    referencias = [(l.tipo, l.y, l.contatos[0][0]) for l in linhas
                   if not l.rompida and l.tipo == ("LTA" if compra else "LTB")]
    for z in horizontais:
        if (not z.rompida and not z.pendente and not z.invertida
                and z.resistencia != compra and len(z.contatos) >= 3):
            referencias.append((tipo, lambda _, y=(z.base+z.topo)/2: y, z.inicio))
    contatos = []
    ultimo = velas[-1]
    for nome, nivel, inicio in referencias:
        anterior = nivel(centro(ultimo))
        distancia = lado*(ultimo.fechamento-anterior)
        if not -h <= distancia <= margem:
            continue
        fluxo = fluxo_chegada(velas, tipo, anterior, forca)
        if fluxo not in ("Exaustão", "Pouco fluxo"):
            continue
        excessos = []
        for c in velas:
            if centro(c) < inicio:
                continue
            y = nivel(centro(c))
            corpo = c.base_corpo if compra else c.topo_corpo
            extremo = c.minima if compra else c.maxima
            excesso = lado*(extremo-y)
            if abs(corpo-y) <= margem and excesso > margem:
                excessos.append(excesso)
        externo = nivel(x)+lado*median(excessos) if len(excessos) >= 2 else None
        contatos.append(Contato(nome, direcao, fluxo, nivel(x), margem,
                                abs(distancia) <= margem, externo))
    return tuple(contatos)


def detectar(contatos, preco, segundo, virada=False):
    marcas = (c.observar(preco, segundo, virada) for c in contatos)
    return min((m for m in marcas if m), key=lambda m: m.modalidade != "Abertura",
               default=None)
