"""Estrutura visual de curto prazo. Y cresce para baixo. Apenas candles fechados."""
from dataclasses import dataclass
from statistics import median, mean

from analysis.linhas import Linha, identificar_linhas, rompimento_recente
from analysis.pivos import identificar_pivos, tendencia_m1, ondas_confirmadas
from analysis.zones import centro


@dataclass(frozen=True)
class Canal:
    superior: Linha
    inferior: Linha
    inicio: float
    fim: float
    tipo: str
    estreitando: bool
    posicao: float

    def meio(self, x):
        return (self.superior.y(x) + self.inferior.y(x)) / 2


def _bordas(velas, topo, h):
    """Três extremos de corpo, separados por afastamentos reais."""
    xs = [centro(c) for c in velas]
    ys = [c.topo_corpo if topo else c.base_corpo for c in velas]
    sinal = 1 if topo else -1
    pontos = [i for i in range(2, len(xs)-2)
              if ys[i] == (min if topo else max)(ys[i-2:i+3])
              and sinal*(ys[i+1]-ys[i]) > 0]
    for pos, a in enumerate(pontos):
        for b in pontos[pos+2:]:
            if b-a < 6 or len(xs)-1-b > 15 or xs[b] <= xs[a]:
                continue
            linha = Linha("teto" if topo else "piso", ((xs[a], ys[a]), (xs[b], ys[b])))
            dist = [sinal*(y-linha.y(x)) for x, y in zip(xs, ys)]
            if min(dist[a:]) < -.2*h:
                continue
            indices = [a]
            for i in pontos[pos+1:]:
                if i > b:
                    break
                j = indices[-1]
                if 3 <= i-j <= 20 and abs(dist[i]) <= .2*h and max(dist[j:i]) >= .55*h:
                    indices.append(i)
            if len(indices) >= 3 and indices[-1] == b:
                yield Linha(linha.tipo, tuple((xs[i], ys[i]) for i in indices))


def _faixa_lateral(velas, h):
    """Duas idas a cada extremidade, alternadas e sem saída de corpo."""
    for n in (30, 24, 18, 15):
        trecho = velas[-n:]
        teto = min(c.topo_corpo for c in trecho)
        piso = max(c.base_corpo for c in trecho)
        if piso-teto < 2*h:
            continue
        visitas = []
        for i, c in enumerate(trecho):
            acima = c.topo_corpo-teto <= .4*h
            abaixo = piso-c.base_corpo <= .4*h
            if acima == abaixo or (visitas and visitas[-1][1] == acima):
                continue
            visitas.append((i, acima))
        if len(visitas) < 4 or any(b-a < 2 for (a,_), (b,_) in zip(visitas, visitas[1:])):
            continue
        x, fim = centro(trecho[0]), centro(trecho[-1])
        if fim <= x:
            continue
        return Canal(Linha("teto", ((x, teto), (fim, teto))),
                     Linha("piso", ((x, piso), (fim, piso))), x, fim, "LATERAL",
                     False, (piso-trecho[-1].fechamento)/(piso-teto))


def _paralelo(velas, linha, h):
    """A inclinação vem da diagonal de três testes. Validar o deslocamento oposto."""
    alta = linha.tipo == "LTA"
    inicio = linha.contatos[0][0]
    trecho = [c for c in velas if centro(c) >= inicio]
    offsets = [linha.y(centro(c))-c.topo_corpo if alta else c.base_corpo-linha.y(centro(c))
               for c in trecho]
    largura = max(offsets)
    if largura < 1.8*h:
        return None
    testes = []
    for i in range(1, len(trecho)-1):
        if largura-offsets[i] > .35*h or offsets[i] < max(offsets[i-1:i+2]):
            continue
        if testes and (i-testes[-1] < 3 or min(offsets[testes[-1]:i]) > largura*.55):
            continue
        testes.append(i)
    if len(testes) < 2 or len(trecho)-1-testes[-1] > 15:
        return None
    fim = centro(trecho[-1])
    deslocamento = -largura if alta else largura
    oposta = Linha("teto" if alta else "piso",
                   tuple((centro(trecho[i]), linha.y(centro(trecho[i]))+deslocamento) for i in testes))
    teto, piso = (oposta, linha) if alta else (linha, oposta)
    return Canal(teto, piso, inicio, fim, "ALTA" if alta else "BAIXA", False,
                 (piso.y(fim)-trecho[-1].fechamento)/largura)


def identificar_canal(velas, linhas):
    if len(velas) < 30:
        return None
    velas = velas[-60:]
    h = median(c.caixa[3] for c in velas[-30:])
    fim = centro(velas[-1])
    tetos = list(_bordas(velas, True, h))
    pisos = list(_bordas(velas, False, h))
    candidatos = []
    for teto in tetos:
        for piso in pisos:
            inicio = max(teto.contatos[0][0], piso.contatos[0][0])
            if min(teto.contatos[-1][0], piso.contatos[-1][0]) <= inicio:
                continue
            inicial = piso.y(inicio)-teto.y(inicio)
            final = piso.y(fim)-teto.y(fim)
            if min(inicial, final) < 1.4*h or final > inicial*1.25:
                continue
            dt, dp = teto.y(inicio)-teto.y(fim), piso.y(inicio)-piso.y(fim)
            estreita = final < .75*inicial
            if max(abs(dt), abs(dp)) <= .5*h:
                tipo = "LATERAL"
            elif min(dt, dp) > .5*h:
                tipo = "ALTA"
            elif max(dt, dp) < -.5*h:
                tipo = "BAIXA"
            elif estreita:
                tipo = "COMPRESSÃO"
            else:
                continue
            if tipo in ("ALTA", "BAIXA"):
                base, sigla = (piso, "LTA") if tipo == "ALTA" else (teto, "LTB")
                if not any(l.tipo == sigla and abs(l.y(fim)-base.y(fim)) <= .4*h
                           and abs(l.y(inicio)-base.y(inicio)) <= .4*h for l in linhas):
                    continue
            posicao = (piso.y(fim)-velas[-1].fechamento)/final
            candidatos.append(Canal(teto, piso, inicio, fim, tipo, estreita, posicao))
    if not candidatos:
        for linha in linhas:
            paralelo = _paralelo(velas, linha, h)
            if paralelo:
                return paralelo
        return _faixa_lateral(velas, h)
    return max(candidatos, key=lambda c: (len(c.superior.contatos)+len(c.inferior.contatos),
                                          -c.inicio))


def _progresso(velas, h):
    caminho = sum(abs(b.fechamento-a.fechamento) for a, b in zip(velas, velas[1:]))
    delta = velas[0].fechamento-velas[-1].fechamento
    return delta/h, abs(delta)/max(1, caminho)


def fluxo_chegada(velas, tipo, nivel, forca):
    """Interpretação visual da aula 1.3, com o nível na escala das velas fechadas."""
    if tipo not in ("SUPORTE", "RESISTÊNCIA") or len(velas) < 6:
        return None
    # Normalizar para que um avanço em direção à faixa seja sempre positivo.
    sentido = 1 if tipo == "SUPORTE" else -1
    trecho = velas[-7:]
    inicio, fim = trecho[-6].fechamento, trecho[-1].fechamento
    if sentido*(fim-inicio) <= 0 or abs(fim-nivel) >= abs(inicio-nivel):
        return None
    h = median(c.caixa[3] for c in velas[-30:])
    passos = [sentido*(b.fechamento-a.fechamento) for a,b in zip(trecho, trecho[1:])]
    corpos = [sentido*(c.fechamento-c.abertura) for c in trecho]
    if passos[-1] < -.25*h or corpos[-1] < -.25*h:
        return None

    # Um disparo isolado após passos pequenos pode esgotar a perna.
    tipico = median(abs(v) for v in corpos[:-1])
    if (tipico <= .6*h and corpos[-1] >= max(1.4*h, 2.5*tipico)
            and passos[-1] >= h and abs(fim-nivel) <= h
            and sum(passos[:-1]) > 0 and max(corpos[:-1]) < .9*h):
        return "Exaustão"

    if (min(passos[-4:]) > 0 and min(corpos[-4:]) > 0
            and corpos[-1] >= .7*h and corpos[-1] >= 1.6*corpos[-4]
            and all(a < b for a,b in zip(corpos[-4:-1], corpos[-3:]))):
        return "Fluxo aumentando"

    if (len(trecho) == 7 and min(corpos) >= .45*h and min(passos) > 0
            and max(corpos) <= 2*min(corpos) and forca == "Forte"):
        return "Muito fluxo"

    # Impulso, uma ou duas velas de correção e fechamento além do extremo anterior.
    for i in range(2, len(passos)-1):
        if passos[i] > -.15*h or sum(passos[i-2:i]) < .6*h:
            continue
        extremo = (max(c.minima for c in trecho[i-1:i+1]) if sentido == 1
                   else min(c.maxima for c in trecho[i-1:i+1]))
        if (sentido*(fim-extremo) > 0 and passos[-1] >= .25*h
                and corpos[-1] >= .4*h and sum(passos) >= h):
            return "Ganhando força"

    sombras = [c.proporcao_pavio_inferior if sentido == 1 else c.proporcao_pavio_superior
               for c in trecho[-3:]]
    if (abs(corpos[-3]) > abs(corpos[-2]) > abs(corpos[-1])
            and sombras[0] < sombras[1] < sombras[2] and sombras[2] >= .35):
        return "Pouco fluxo"
    if (forca in ("Fraco", "Desacelerando") or
            (min(passos) < 0 and mean(c.proporcao_corpo for c in trecho) < .45)):
        return "Pouco fluxo"
    return "Forte" if forca == "Forte" else None


def forca_movimento(velas, h):
    """Compara progressão e proporção dos corpos em dois blocos consecutivos."""
    def impulso(bloco):
        d, eficiencia = _progresso(bloco, h)
        corpos = mean(c.proporcao_corpo for c in bloco)
        return abs(d)*eficiencia*corpos

    anterior, atual = impulso(velas[-12:-6]), impulso(velas[-6:])
    if anterior >= .9 and atual < anterior*.45:
        return "Desacelerando"
    if atual >= 1.4:
        return "Forte"
    if atual >= .45:
        return "Moderado"
    return "Fraco"


@dataclass(frozen=True)
class Estrutura:
    linhas: tuple
    canal: Canal | None
    forca: str
    organizada: bool
    confusa: bool


def analisar_estrutura(velas, linhas=None):
    velas = velas[-60:]
    if linhas is None:
        linhas = identificar_linhas(velas)
    h = median(c.caixa[3] for c in velas[-30:])
    canal = identificar_canal(velas, linhas)
    trecho = velas[-15:]
    d, eficiencia = _progresso(trecho, h)
    sobreposicao = mean(max(0, min(a.minima,b.minima)-max(a.maxima,b.maxima)+1) /
                       min(a.caixa[3], b.caixa[3]) for a,b in zip(trecho, trecho[1:]))
    organizada = bool(canal) or (abs(d) >= 2 and eficiencia >= .45)
    confusa = not canal and eficiencia < .22 and sobreposicao > .75
    return Estrutura(linhas, canal, forca_movimento(velas, h), organizada, confusa)


def pernas_opostas(velas, h):
    """Duas pernas com progressão própria, mesmo que o deslocamento total seja baixo."""
    a, ea = _progresso(velas[-30:-15], h)
    b, eb = _progresso(velas[-15:], h)
    return a*b < 0 and min(abs(a), abs(b)) >= 2 and min(ea, eb) >= .45


def _predominio(velas, h):
    # Medianas evitam que uma vela isolada determine o sentido de todo o trecho.
    n = len(velas)
    niveis = [median(c.fechamento for c in velas[n*i//4:n*(i+1)//4]) for i in range(4)]
    delta = (niveis[0]-niveis[-1])/h
    if abs(delta) < 2:
        return 0
    sinal = 1 if delta > 0 else -1
    passos = [sinal*(a-b)/h for a,b in zip(niveis, niveis[1:])]
    return sinal if min(passos) >= -.5 and sum(p > .25 for p in passos) >= 2 else 0


def _reteste_recente(linha, velas, h):
    """Reação na diagonal já confirmada, sem antecipar o próximo pivô."""
    teste, volta = velas[-2:]
    if centro(teste) <= linha.contatos[-1][0] + 2.5*(centro(volta)-centro(teste)):
        return False
    alta = linha.tipo == "LTA"
    borda = teste.base_corpo if alta else teste.topo_corpo
    sinal = 1 if alta else -1
    return (abs(borda-linha.y(centro(teste))) <= .2*h
            and volta.alta == alta and teste.alta != alta
            and sinal*(teste.fechamento-volta.fechamento) >= .4*h)


def _pausa_apos_rompimento(velas, h):
    """A diagonal perdeu o apoio e os fechamentos ainda estão junto ao corte."""
    ultimos = [c.fechamento for c in velas[-3:]]
    if max(ultimos) - min(ultimos) > .75*h:
        return False
    corte = rompimento_recente(velas)
    if not corte:
        return False
    linha, x = corte
    trecho = [c for c in velas if c.caixa[0] >= x]
    if len(trecho) < 3:
        return False
    lado = 1 if linha.tipo == "LTA" else -1
    fechamentos = [c.fechamento for c in trecho]
    return (lado*(fechamentos[0]-linha.y(centro(trecho[0]))) > .2*h
            and max(fechamentos)-min(fechamentos) <= .75*h
            and all(lado*(c.fechamento-linha.y(centro(c))) > 0 for c in trecho))


def avancos_mesmo_grafico(antes, agora):
    """Alinha as últimas velas fechadas mesmo com deslocamento e reescala."""
    if min(len(antes), len(agora)) < 30:
        return None
    base = antes[-12:]
    for n in range(4):
        atual = agora[len(agora)-12-n:len(agora)-n]
        h = median(c.caixa[3] for c in atual)
        escala = h / max(1, median(c.caixa[3] for c in base))
        erros = [b.fechamento - escala*a.fechamento for a,b in zip(base, atual)]
        deslocamento = median(erros)
        if sum(a.alta == b.alta and abs(e-deslocamento) <= max(3, .18*h)
               and abs(a.caixa[3]*escala-b.caixa[3]) <= max(3, .2*h)
               for a,b,e in zip(base, atual, erros)) >= 10:
            return n
    return None


def projetar_linha(linha, antes, agora, avancos):
    """Reencontra os contatos originais na escala atual, sem refazer o traçado."""
    if linha is None or avancos is None:
        return None
    indices = {centro(c): i-len(antes)-avancos for i,c in enumerate(antes)}
    pontos = []
    for x, _ in linha.contatos:
        i = indices.get(x)
        if i is None or i < -len(agora):
            return None
        c = agora[i]
        pontos.append((centro(c), c.base_corpo if linha.tipo == "LTA" else c.topo_corpo))
    alinhadas = agora[len(agora)-12-avancos:len(agora)-avancos]
    escala = median(c.caixa[3] for c in alinhadas) / max(1, median(c.caixa[3] for c in antes[-12:]))
    return Linha(linha.tipo, tuple(pontos), linha.ajuste*escala)


def _continuidade(velas, anterior, linha, pivos, estado, h):
    alta = anterior == "ALTA"
    lado = 1 if alta else -1
    if linha:
        # O pavio pode atravessar. Apenas fechamento além da margem invalida.
        if any(lado*(c.fechamento-linha.y(centro(c))) > max(2, .2*h)
               for c in velas if centro(c) > linha.contatos[-1][0]):
            return "TRANSIÇÃO"
        return anterior
    if estado in ("topo rompido", "fundo rompido"):
        return "TRANSIÇÃO"
    if estado == "lateral":
        return None
    ondas = ondas_confirmadas(velas, pivos)
    if len(ondas) < 4 or centro(ondas[-1].candle) < centro(velas[-11]):
        return None
    recentes = ondas[-4:]
    defesa = next(p for p in reversed(recentes) if p.topo != alta)
    if lado*(velas[-1].fechamento-defesa.y) > .1*h:
        return "TRANSIÇÃO"
    if estado in ("alta", "baixa") and estado.upper() != anterior:
        return "TRANSIÇÃO"
    if (recentes[-1].candle == velas[-3]
            and lado*(recentes[-1].y-recentes[-3].y) > .1*h):
        return "TRANSIÇÃO"
    return anterior


def classificar_tendencia(velas, nota, estrutura, *, anterior=None, linha=None):
    if nota not in ("MÉDIO", "BOM"):
        return None
    if len(velas) < 30:
        return "SEM DADOS"
    velas = velas[-60:]
    h = median(c.caixa[3] for c in velas[-30:])
    xs = [centro(c) for c in velas]
    passos = [b-a for a,b in zip(xs,xs[1:])]
    if min(passos) <= 0 or max(passos) > 2.2*median(passos):
        return "SEM DADOS"
    pivos = identificar_pivos(velas)
    estado = tendencia_m1(velas, pivos)
    d, eficiencia = _progresso(velas[-15:], h)
    curto, _ = _progresso(velas[-6:], h)
    if anterior in ("ALTA", "BAIXA"):
        tipo = "LTA" if anterior == "ALTA" else "LTB"
        linha = linha or next((l for l in estrutura.linhas if l.tipo == tipo), None)
        leitura = _continuidade(velas, anterior, linha, pivos, estado, h)
        if leitura and (linha or not estrutura.canal):
            return leitura
    if estrutura.canal and estrutura.canal.tipo == "COMPRESSÃO":
        return "INDEFINIDA"
    # Uma correção curta pode esconder uma diagonal que começou antes
    # da janela local. Não sobrepor uma direção contrária dos pivôs.
    if estado == "estrutura indefinida" and len(estrutura.linhas) == 1:
        longa = estrutura.linhas[0]
        sentido = 1 if longa.tipo == "LTA" else -1
        if (longa.contatos[0][0] < xs[0] and longa.contatos[-1][0] >= xs[-15]
                and sentido*curto >= -2 and not longa.rompida):
            return "ALTA" if sentido == 1 else "BAIXA"
    if not estrutura.canal and _pausa_apos_rompimento(velas, h):
        return "INDEFINIDA"
    if anterior == "TRANSIÇÃO" and not estrutura.canal:
        # Sem novo extremo confirmado, o mesmo pivô que precedeu a quebra
        # não deve reativar a direção antiga no fechamento seguinte.
        ondas = ondas_confirmadas(velas, pivos)
        if not ondas or centro(ondas[-1].candle) < centro(velas[-11]):
            return "INDEFINIDA"
        if ondas[-1].candle != velas[-3]:
            return "TRANSIÇÃO"
        if estado not in ("alta", "baixa", "lateral") and not estrutura.linhas:
            return "INDEFINIDA"
    fortes = {1 if l.tipo == "LTA" else -1 for l in estrutura.linhas
              if (len(l.contatos) >= 4 and l.contatos[-1][0] >= xs[-15])
              or _reteste_recente(l, velas, h)}
    if len(fortes) == 1:
        sentido = fortes.pop()
        if sentido*d >= -.7 and sentido*curto >= -2:
            return "ALTA" if sentido > 0 else "BAIXA"
    if estado in ("topo rompido", "fundo rompido"):
        return "TRANSIÇÃO"
    lateral = estado == "lateral" or (estrutura.canal and estrutura.canal.tipo == "LATERAL")
    anterior = _predominio(velas, h)
    if not lateral and (pernas_opostas(velas, h) or (anterior*d <= -2 and eficiencia >= .4)):
        return "TRANSIÇÃO"
    direcoes = set()
    if estado in ("alta", "baixa", "lateral"):
        direcoes.add(estado.upper())
    if estrutura.canal and estrutura.canal.tipo != "COMPRESSÃO":
        direcoes.add(estrutura.canal.tipo)
    if not direcoes:
        if anterior:
            direcoes.add("ALTA" if anterior > 0 else "BAIXA")
        if abs(d) >= 2 and eficiencia >= .45:
            direcoes.add("ALTA" if d > 0 else "BAIXA")
        for l in estrutura.linhas:
            if l.contatos[-1][0] >= xs[-15] and abs(d) >= .8:
                direcoes.add("ALTA" if l.tipo == "LTA" else "BAIXA")
    if len(direcoes) != 1:
        return "INDEFINIDA"
    direcao = direcoes.pop()
    if direcao == "LATERAL":
        if not estrutura.canal:
            recentes = [p for p in pivos if centro(p.candle) >= centro(velas[-30])]
            teto = [p.y for p in recentes if p.topo][-1]
            piso = [p.y for p in recentes if not p.topo][-1]
            if not teto-.15*h <= velas[-1].fechamento <= piso+.15*h or piso-teto < 1.4*h:
                return "TRANSIÇÃO" if piso-teto >= 1.4*h else "INDEFINIDA"
        return direcao
    sinal = 1 if direcao == "ALTA" else -1
    if sinal*curto < -2 or (sinal*d < -.7 and sinal != anterior):
        return "TRANSIÇÃO" if eficiencia >= .35 or sinal*curto < -2 else "INDEFINIDA"
    return direcao
