"""Região em observação, sem autorizar sinal. Y cresce para baixo."""
from dataclasses import dataclass, replace
from statistics import median

from analysis.zones import Zona, medir, centro, confirmada_por_corpos
from analysis.movimento import avancos_mesmo_grafico
from analysis.padroes import referencias
from analysis.support_resistance import cortes_repetidos, MIN_REGIAO


@dataclass(frozen=True)
class Regiao:
    tipo: str
    y: float
    distancia: float
    forca: str = "MÉDIA"
    confluencias: tuple = ()
    margem: float = 0
    piso_rrc: bool = False
    origem_diagonal: str = ""


@dataclass
class MarcacoesM1:
    """Referências confirmadas no início da vela, na escala daquele quadro."""
    velas: list
    x: float
    linhas: tuple
    zonas: list
    respeitadas: list
    regiao: Regiao | None = None
    rompidas: tuple = ()
    canal: object = None
    chaves: tuple = ()
    retornos: tuple = ()
    contatos_simulados: tuple = ()
    marca: object = None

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
                                            self.linhas + self.retornos, self.rompidas, self.x, preco, anterior=self.regiao,
                                            canal=self.canal, chaves=self.chaves)
        visiveis = self.linhas + tuple(l for l in self.retornos
                                       if self.regiao and self.regiao.origem_diagonal == l.tipo)
        linhas = tuple(replace(l, contatos=tuple((x+dx,y(v)) for x,v in l.contatos),
                               ajuste=l.ajuste*escala) for l in visiveis)
        zonas = [replace(z, inicio=z.inicio+dx, fim=z.fim+dx,
                         contatos=[x+dx for x in z.contatos], topo=y(z.topo), base=y(z.base))
                 for z in self.zonas]
        regiao = (replace(self.regiao, y=y(self.regiao.y), margem=self.regiao.margem*escala,
                          distancia=self.regiao.distancia*escala) if self.regiao else None)
        return linhas, zonas, regiao


def _percurso_rrc(distancias, saida, h, atual):
    """Distâncias à borda no lado rompido, em ordem de fechamento."""
    passo = .25*h
    minimo = max(h, saida + passo)
    pico = 0
    recuo = None
    retomou = False
    for distancia in distancias:
        if distancia < 0:
            return False
        if retomou:
            continue
        if distancia <= .5*h:
            # Uma volta precoce não pode virar confirmação no futuro.
            return False
        pico = max(pico, distancia)
        if pico < minimo:
            continue
        if recuo is None:
            if pico - distancia >= passo:
                recuo = distancia
        else:
            recuo = min(recuo, distancia)
            retomou = distancia - recuo >= passo
    return retomou and atual <= .5*h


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
    return (_percurso_rrc(distancias, afastamento(saida.fechamento), h, afastamento(preco))
            and confirmada_por_corpos(z, antes))


def selecionar_regiao(velas, tendencia, horizontais, linhas, rompidas, x, preco, *,
                      anterior=None, canal=None, chaves=None):
    if tendencia not in ("ALTA", "BAIXA", "LATERAL") or len(velas) < 30:
        return None
    velas = velas[-60:]
    h = median(c.caixa[3] for c in velas[-30:])
    # Uma passagem intravela não desfaz o nível que já estava em observação.
    if anterior and anterior.tipo != "RRC":
        piso = anterior.tipo in ("SUPORTE", "LTA")
        if (piso and preco >= anterior.y) or (not piso and preco <= anterior.y):
            return replace(anterior, distancia=abs(preco-anterior.y))
    candidatas = []
    if chaves is None:
        chaves = referencias(velas[:-1])
    passo = max(1, median(centro(b)-centro(a) for a,b in zip(velas, velas[1:])))

    def incluir(tipo, y, distancia, contatos, reacoes=(), margem=0, piso_rrc=False,
                origem_diagonal=""):
        apoios = []
        if any(abs(n-y) <= .2*h for n in chaves):
            apoios.append("Candle-chave")
        if canal and abs(canal.meio(x)-y) <= .2*h:
            apoios.append("50% do canal")
        for linha in linhas:
            if not linha.rompida and linha.contatos != contatos and abs(linha.y(x)-y) <= .2*h:
                apoios.append(linha.tipo)
        diagonal = tipo in ("LTA", "LTB")
        if diagonal and any(not z.rompida and not z.pendente and len(z.contatos) >= 3
                            and abs((z.topo+z.base)/2-y) <= .2*h for z in horizontais):
            apoios.append("Horizontal")
        xs = [p[0] for p in contatos] if diagonal else contatos
        espacados = len(xs) >= 3 and (xs[-1]-xs[0]) >= 5*passo*(len(xs)-1)
        favor = tendencia == ("ALTA" if tipo in ("SUPORTE","LTA") or piso_rrc else "BAIXA")
        pontos = (len(xs) >= 4) + espacados + (sum(r >= h for r in reacoes) >= 2) + favor
        pontos += len(set(apoios))
        forca = "FORTE" if pontos >= 3 else "MÉDIA" if pontos >= 1 else "FRACA"
        candidatas.append(Regiao(tipo, y, distancia, forca, tuple(dict.fromkeys(apoios)),
                                 margem, piso_rrc, origem_diagonal))
    # A proximidade é medida até a borda mais próxima, não até o centro.
    for z in rompidas:
        distancia = max(0, z.topo-preco, preco-z.base)
        if distancia <= h and _retorno(z, velas, h, preco):
            incluir("RRC", (z.topo+z.base)/2, distancia, z.contatos, z.reacoes,
                    (z.base-z.topo)/2, z.resistencia)
    for z in horizontais:
        if z.rompida or z.pendente or len(z.contatos) < 3:
            continue
        distancia = max(0, z.topo-preco, preco-z.base)
        if distancia <= h:
            tipo = "RESISTÊNCIA" if z.resistencia else "SUPORTE"
            incluir(tipo, (z.topo+z.base)/2, distancia, z.contatos, z.reacoes, (z.base-z.topo)/2)
    for linha in linhas:
        y = linha.y(x)
        distancia = abs(y-preco)
        if linha.rompida:
            # LTA rompida vira teto. LTB rompida vira piso. Uma quebra
            # isolada sem afastamento e retorno ainda não é um reteste.
            lado = 1 if linha.tipo == "LTA" else -1
            excesso = lado*(preco-y)
            # A abertura do candle de retorno também documenta o afastamento.
            # Só considerar os corpos do lado rompido, nunca a ponta do pavio.
            afastamento = max((max(lado*(p-linha.y(centro(c)))
                                   for p in (c.abertura, c.fechamento))
                               for c in velas[-16:] if centro(c) > linha.contatos[-1][0]),
                              default=0)
            if (-.25*h <= excesso <= .35*h
                    and afastamento >= max(.4*h, excesso+.3*h)):
                incluir("RRC", y, distancia, tuple(p[0] for p in linha.contatos),
                        margem=.2*h, piso_rrc=lado < 0, origem_diagonal=linha.tipo)
            continue
        if len(linha.contatos) >= 3 and distancia <= h:
            incluir(linha.tipo, y, distancia, linha.contatos)
    return min(candidatas, key=lambda r: (-len(r.confluencias), r.distancia), default=None)
