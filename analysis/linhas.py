"""Linhas locais confirmadas por reações de corpos de velas fechadas."""
from dataclasses import dataclass
from statistics import median

from analysis.support_resistance import toque_espacado


@dataclass(frozen=True)
class Linha:
    tipo: str
    contatos: tuple[tuple[float, float], ...]
    ajuste: float = 0
    rompida: bool = False

    def y(self, x):
        a, b = self.contatos[0]
        c, d = self.contatos[-1]
        return b + (d-b) * (x-a) / (c-a) + self.ajuste


def _margem_corpo(altura):
    # Tolerância de leitura da borda, independente do tamanho do pavio.
    return min(5, max(2.5, .07 * altura))


def _candidatas(velas, lado, altura):
    # Espelhar a LTB para procurar os mesmos recuos nos dois sentidos.
    xs = [c.caixa[0] + c.caixa[2]/2 for c in velas]
    bordas = [c.base_corpo if lado == 1 else -c.topo_corpo for c in velas]
    margem = _margem_corpo(altura)
    extremos = [i for i in range(2, len(velas)-2)
                if bordas[i] == max(bordas[i-2:i+3])
                and bordas[i] > bordas[i+1]]
    for pos, inicio in enumerate(extremos):
        for fim in extremos[pos+2:]:
            if len(velas)-1-fim > 18 or xs[fim] <= xs[inicio]:
                continue
            queda = bordas[inicio] - bordas[fim]
            if queda < .55 * altura:
                continue
            # Ajuste entre extremos observados. Nunca usar velas em formação.
            inclinacao = queda / (xs[fim]-xs[inicio])
            dist = [bordas[inicio] - inclinacao*(x-xs[inicio]) - y
                    for x, y in zip(xs, bordas)]
            # Compensar só o arredondamento, sem absorver um corte grande.
            ajuste = min(2.5, max(0, -min(dist[inicio:]) / 2))
            if min(dist[inicio:]) + ajuste < -margem:
                continue
            indices = [inicio]
            for i in extremos[pos+1:]:
                if i > fim:
                    break
                j = indices[-1]
                perto = abs(dist[i]+ajuste) <= margem
                if (toque_espacado(i, j) and perto and bordas[i] < bordas[j]
                        and max(dist[j:i]) >= .55 * altura):
                    indices.append(i)
            # Não unir oscilações distantes sem novos testes da linha.
            if (len(indices) < 3 or indices[-1] != fim
                    or any(b-a > 20 for a, b in zip(indices, indices[1:]))):
                continue
            contatos = tuple((xs[i], lado * bordas[i]) for i in indices)
            yield Linha("LTA" if lado == 1 else "LTB", contatos, lado * ajuste)


def identificar_linhas(fechados):
    """Uma linha principal e, se distinta, uma linha mais recente."""
    if len(fechados) < 30:
        return ()
    velas = fechados[-60:]
    altura = median(c.caixa[3] for c in velas[-30:])
    candidatas = [l for lado in (1, -1) for l in _candidatas(velas, lado, altura)]
    escolhidas = []
    for linha in sorted(candidatas, key=lambda l: (len(l.contatos), l.contatos[-1][0],
                                                   -l.contatos[0][0]), reverse=True):
        if any(linha.tipo == outra.tipo and
               (linha.contatos[0][0] <= outra.contatos[0][0] or
                abs(outra.y(linha.contatos[0][0])-linha.contatos[0][1]) < .5 * altura)
               for outra in escolhidas):
            continue
        escolhidas.append(linha)
        if len(escolhidas) == 2:
            break
    return tuple(escolhidas)


def rompimento_recente(fechados):
    """Última diagonal confirmada antes de um corte de corpo."""
    for n in range(1, min(10, len(fechados)-30)+1):
        antes = fechados[:-n]
        linhas = identificar_linhas(antes)
        if not linhas:
            continue
        c = fechados[-n]
        x = c.caixa[0] + c.caixa[2]/2
        margem = max(2, .2 * median(v.caixa[3] for v in antes[-30:]))
        for linha in linhas:
            y = linha.y(x)
            excesso = c.base_corpo-y if linha.tipo == "LTA" else y-c.topo_corpo
            if excesso > margem and estado_diagonal(linha, fechados[-n:], margem) < 2:
                return linha, c.caixa[0]
        break
    return None


def estado_diagonal(linha, velas, margem):
    """0 intacta, 1 rompida, 2 descartada. Cada corpo conta no máximo uma vez."""
    lado = 1 if linha.tipo == "LTA" else -1
    cortes = 0
    for c in velas:
        x = c.caixa[0] + c.caixa[2]/2
        if x <= linha.contatos[-1][0]:
            continue
        nivel = linha.y(x)
        abertura = lado*(c.abertura-nivel)
        fechamento = lado*(c.fechamento-nivel)
        if not cortes and fechamento > margem:
            cortes = 1
        elif cortes and ((abertura > margem and fechamento < -margem)
                         or (abertura < -margem and fechamento > margem)):
            return 2
    return cortes


def acompanhar_diagonais(fechados, *, incluir_rrc=True):
    """Confirma três reações antes de examinar a quebra, sem reajustar no retorno."""
    velas = fechados[-120:]
    if len(velas) < 30:
        return (), ()
    xs = [c.caixa[0]+c.caixa[2]/2 for c in velas]
    locais = identificar_linhas(velas)
    ativas, rompidas = [], []
    for tipo, lado in (("LTA", 1), ("LTB", -1)):
        bordas = [c.base_corpo if lado == 1 else -c.topo_corpo for c in velas]
        pivos = [i for i in range(2, len(velas)-2)
                 if bordas[i] == max(bordas[i-2:i+3]) and bordas[i] > bordas[i+1]]
        opcoes = []
        for fim in pivos:
            if len(velas)-fim > 46:
                continue
            h = median(c.caixa[3] for c in velas[max(0,fim-27):fim+3])
            margem = max(2, .2*h)
            tolerancia_corpo = _margem_corpo(h)
            for inicio in pivos:
                if fim-inicio < 8 or xs[fim] <= xs[inicio]:
                    continue
                queda = bordas[inicio]-bordas[fim]
                if queda < .32*h:
                    continue
                taxa = queda/(xs[fim]-xs[inicio])
                def desvio(i):
                    return bordas[i]-bordas[inicio]+taxa*(xs[i]-xs[inicio])
                excesso = max(desvio(i) for i in range(inicio+1, fim+3))
                ajuste = max(0, excesso - tolerancia_corpo)
                if ajuste > 2.5:
                    continue
                meios = [i for i in pivos if 3 <= i-inicio <= 45 and 3 <= fim-i <= 45
                         and bordas[inicio] > bordas[i] > bordas[fim]
                         and abs(desvio(i)-ajuste) <= tolerancia_corpo
                         and bordas[inicio]-min(bordas[inicio:i]) >= .48*h
                         and bordas[i]-min(bordas[i:fim]) >= .48*h]
                if not meios:
                    continue
                meio = min(meios, key=lambda i: abs(desvio(i)))
                indices = [inicio, meio, fim]
                linha = Linha(tipo, tuple((xs[i], lado*bordas[i]) for i in indices), lado*ajuste)
                estado = estado_diagonal(linha, velas[fim+1:], margem)
                if estado == 0 and any(desvio(i)-ajuste > tolerancia_corpo
                                       for i in range(fim+3, len(velas))):
                    # Suspender como apoio sem promover um desvio a RRC.
                    continue
                if estado == 0 and fim-inicio < 30:
                    continue
                opcoes.append(((fim-inicio, -abs(desvio(meio))), linha, estado))
        if opcoes:
            _, linha, estado = max(opcoes, key=lambda item: item[0])
            # Preservar a primeira confirmação se um novo apoio só refinaria
            # a mesma reta. Um retorno não pode deslocar o limite de corte.
            tolerancia = .4*median(c.caixa[3] for c in velas[-30:])
            proximas = [o for o in opcoes if o[1].contatos[0] == linha.contatos[0]
                        and abs(o[1].y(xs[-1])-linha.y(xs[-1])) <= tolerancia]
            _, linha, estado = min(proximas, key=lambda o: o[1].contatos[-1][0])
            if estado == 0:
                ativas.append(linha)
            elif estado == 1 and incluir_rrc:
                rompidas.append(Linha(tipo, linha.contatos, linha.ajuste, rompida=True))
            # Não recriar a mesma diagonal ajustando-a aos corpos do reteste.
            locais = tuple(l for l in locais if l.tipo != tipo or
                           abs(l.y(xs[-1])-linha.y(xs[-1])) > tolerancia)
    return tuple((ativas+list(locais))[:2]), tuple(rompidas)
