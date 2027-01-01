"""Região em observação, sem autorizar sinal. Y cresce para baixo."""
from dataclasses import dataclass, replace
from statistics import median

from analysis.zones import Zona, medir, centro
from analysis.movimento import avancos_mesmo_grafico
from analysis.support_resistance import cortes_repetidos, MIN_REGIAO


@dataclass(frozen=True)
class Regiao:
    tipo: str
    y: float
    distancia: float


@dataclass
class MarcacoesM1:
    """Referências confirmadas no início da vela, na escala daquele quadro."""
    velas: list
    x: float
    linhas: tuple
    zonas: list
    respeitadas: list
    regiao: Regiao | None = None

    def escala_atual(self, velas, ativo):
        if avancos_mesmo_grafico(self.velas, velas) != 0:
            return None
        antes, agora = self.velas[-12:], velas[-12:]
        dx = median(centro(b)-centro(a) for a,b in zip(antes, agora))
        if ativo and abs(ativo[0]-self.x-dx) > max(3, .45*ativo[2]):
            return None
        if any(abs(centro(b)-centro(a)-dx) > 2 for a,b in zip(antes, agora)):
            return None
        # A plataforma pode redimensionar o eixo Y durante uma única vela.
        pares = [(a.fechamento,b.fechamento) for a,b in zip(antes, agora)]
        pares.extend((a.maxima,b.maxima) for a,b in zip(antes, agora))
        pares.extend((a.minima,b.minima) for a,b in zip(antes, agora))
        razoes = [(v-y)/(u-x) for x,y in pares for u,v in pares if u-x >= 5]
        escala = median(razoes) if razoes else 1
        if escala <= 0:
            return None
        dy = median(y-escala*x for x,y in pares)
        return dx, escala, dy

    def projetar(self, transformacao, ativo, tendencia):
        dx, escala, dy = transformacao
        def y(valor):
            return valor*escala+dy
        if ativo:
            preco = (ativo[1]-dy)/escala
            self.regiao = selecionar_regiao(self.velas, tendencia, self.respeitadas,
                                            self.linhas, (), self.x, preco, anterior=self.regiao)
        linhas = tuple(replace(l, contatos=tuple((x+dx,y(v)) for x,v in l.contatos),
                               ajuste=l.ajuste*escala) for l in self.linhas)
        zonas = [replace(z, inicio=z.inicio+dx, fim=z.fim+dx,
                         contatos=[x+dx for x in z.contatos], topo=y(z.topo), base=y(z.base))
                 for z in self.zonas]
        regiao = replace(self.regiao, y=y(self.regiao.y)) if self.regiao else None
        return linhas, zonas, regiao


def _retorno(z, velas, h, preco):
    # medir confirma a saída no segundo fechamento externo. Só o primeiro
    # pode atravessar o nível. Verificar a força ANTES de contar a saída.
    grupo = [c for c in velas if c.caixa[0] >= z.inicio]
    meio = (z.topo + z.base)/2
    if cortes_repetidos(grupo, meio):
        return False
    cortes = [i for i,c in enumerate(grupo)
              if c.topo_corpo < meio-1 and c.base_corpo > meio+1]
    if len(cortes) != 1 or cortes[0] < MIN_REGIAO:
        return False
    i = cortes[0]
    antes, saida, depois = grupo[:i], grupo[i], grupo[i+1:]
    if not depois or depois[0].caixa[0]+depois[0].caixa[2]-1 != z.fim:
        return False
    lado = -1 if z.resistencia else 1
    borda = z.topo if z.resistencia else z.base
    def afastamento(y):
        return lado*(y-borda)
    if afastamento(saida.fechamento) <= 0 or lado*(preco-meio) < 0:
        return False
    origem = Zona(z.resistencia, z.inicio, z.fim, z.topo, z.base, [], [])
    medir(origem, antes, median(c.caixa[2] for c in antes))
    if (origem.rompida or origem.pendente or len(origem.contatos) < 3
            or sum(r >= h for r in origem.reacoes) < 2):
        return False
    distancias = [afastamento(c.fechamento) for c in depois]
    if min(distancias) < 0:
        return False
    pico = max(distancias)
    return (pico >= max(h, afastamento(saida.fechamento)+.25*h)
            and afastamento(preco) <= pico-.25*h)


def selecionar_regiao(velas, tendencia, horizontais, linhas, rompidas, x, preco, *, anterior=None):
    if tendencia not in ("ALTA", "BAIXA", "LATERAL") or len(velas) < 30:
        return None
    velas = velas[-60:]
    h = median(c.caixa[3] for c in velas[-30:])
    # Uma passagem intravela não desfaz o nível que já estava em observação.
    if anterior:
        piso = anterior.tipo in ("SUPORTE", "LTA")
        if (piso and preco >= anterior.y) or (not piso and preco <= anterior.y):
            return replace(anterior, distancia=abs(preco-anterior.y))
    candidatas = []
    # A proximidade é medida até a borda mais próxima, não até o centro.
    for z in rompidas:
        distancia = max(0, z.topo-preco, preco-z.base)
        if distancia <= h and _retorno(z, velas, h, preco):
            candidatas.append(Regiao("RRC", (z.topo+z.base)/2, distancia))
    for z in horizontais:
        if z.rompida or z.pendente or len(z.contatos) < 3:
            continue
        distancia = max(0, z.topo-preco, preco-z.base)
        if distancia <= h:
            tipo = "RESISTÊNCIA" if z.resistencia else "SUPORTE"
            candidatas.append(Regiao(tipo, (z.topo+z.base)/2, distancia))
    for linha in linhas:
        y = linha.y(x)
        distancia = abs(y-preco)
        if len(linha.contatos) >= 3 and distancia <= h:
            candidatas.append(Regiao(linha.tipo, y, abs(distancia)))
    return min(candidatas, key=lambda r: r.distancia, default=None)
