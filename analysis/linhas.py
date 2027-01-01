"""Linhas locais confirmadas por reações de corpos de velas fechadas."""
from dataclasses import dataclass
from statistics import median

from analysis.support_resistance import toque_espacado


@dataclass(frozen=True)
class Linha:
    tipo: str
    contatos: tuple[tuple[float, float], ...]
    ajuste: float = 0

    def y(self, x):
        a, b = self.contatos[0]
        c, d = self.contatos[-1]
        return b + (d-b) * (x-a) / (c-a) + self.ajuste


def _candidatas(velas, lado, altura):
    # Espelhar a LTB para procurar os mesmos recuos nos dois sentidos.
    xs = [c.caixa[0] + c.caixa[2]/2 for c in velas]
    bordas = [c.base_corpo if lado == 1 else -c.topo_corpo for c in velas]
    margem = max(2, .2 * altura)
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
            # Centralizar a faixa de tolerância até o último fechamento.
            ajuste = max(0, -min(dist[inicio:]) / 2)
            if ajuste > margem or min(dist[inicio:]) + ajuste < -margem:
                continue
            indices = [inicio]
            for i in extremos[pos+1:]:
                if i > fim:
                    break
                j = indices[-1]
                pavio = velas[i].pavio_inferior if lado == 1 else velas[i].pavio_superior
                perto = dist[i]+ajuste <= margem + min(pavio, margem/2)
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
            if excesso > margem:
                return linha, c.caixa[0]
        break
    return None
