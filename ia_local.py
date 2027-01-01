"""Classificação local pela proximidade com exemplos avaliados (k-NN)."""
from collections import Counter, defaultdict
import json
from statistics import median

import numpy as np

import avaliacoes
import coleta
from models.candle import Candle
from analysis.grafico import pontuar_grafico


def medidas(velas):
    if len(velas) < 30:
        return None
    trecho = velas[-30:]
    h = max(1, median(c.caixa[3] for c in trecho))
    vetor = []
    for n in (6, 15, 30):
        grupo = trecho[-n:]
        alturas = [c.caixa[3] / h for c in grupo]
        corpos = [c.altura_corpo / h for c in grupo]
        altas = [int(c.alta) for c in grupo]
        vetor.extend((np.std(alturas), np.std(corpos), np.mean(corpos), np.mean(altas),
                      np.mean([c.proporcao_corpo for c in grupo]),
                      np.mean([max(c.pavio_superior,c.pavio_inferior)/h for c in grupo]),
                      np.mean([.5 <= a <= 1.5 for a in alturas]),
                      (grupo[0].abertura-grupo[-1].fechamento)/h,
                      sum(a != b for a,b in zip(altas,altas[1:]))/n))
    for c in trecho[-3:]:
        vetor.extend(((c.abertura-c.fechamento)/h, c.pavio_superior/h,
                      c.pavio_inferior/h, (c.fechamento-trecho[-1].fechamento)/h))
    vetor.append(pontuar_grafico(velas))
    return [float(x) for x in vetor]


def exemplos():
    for pasta in (coleta.BASE, avaliacoes.BASE):
        for arquivo in sorted(pasta.glob("*/dados.json")):
            try:
                dados = json.loads(arquivo.read_text(encoding="utf8"))
                if pasta == coleta.BASE:
                    velas = [Candle(tuple(c["caixa"]), c["fechamento"], c["corpo"], c["alta"])
                             for c in dados["candles_px"]]
                    vetor = medidas(velas)
                    rotulos = {"Gráfico": dados["classe"].replace("MEDIO","MÉDIO")}
                else:
                    vetor = dados.get("medidas")
                    rotulos = {k:v["classe"] for k,v in dados["avaliacoes"].items()}
                if isinstance(vetor, list) and len(vetor) == 40 and np.isfinite(vetor).all():
                    yield vetor, rotulos
            except (ValueError, KeyError, AttributeError, OSError, TypeError, ZeroDivisionError):
                continue


class Vizinhos:
    def __init__(self, grupo, campo):
        self.colunas = {"Gráfico": [18,19,20,22,23,24,39], "Candle": list(range(27,39))}
        self.indices = self.colunas.get(campo, list(range(39)))
        dados = np.asarray(list(grupo))[:, self.indices]
        self.media = dados.mean(axis=0)
        self.escala = np.maximum(dados.std(axis=0), .01)
        if campo == "Gráfico":
            # A nota estrutural reúne canal, linhas, horizontais e regularidade.
            self.escala[-1] /= 2
        self.x = (dados-self.media)/self.escala
        self.y = list(grupo.values())

    def prever(self, vetor):
        alvo = (np.asarray(vetor)[self.indices]-self.media)/self.escala
        distancias = np.linalg.norm(self.x-alvo, axis=1)
        votos = Counter()
        for i in np.argsort(distancias)[:5]:
            votos[self.y[i]] += 1/max(.001, distancias[i])
        return votos.most_common(1)[0][0]


class Assistente:
    def __init__(self):
        self.modelos = {}
        self.totais = {}
        self.versao = 0

    def treinar(self):
        grupos = defaultdict(dict)
        for vetor, rotulos in exemplos():
            for campo, classe in rotulos.items():
                if classe in avaliacoes.CLASSES.get(campo, ()):
                    grupos[campo][tuple(vetor)] = classe
        novos = {}
        for campo, grupo in grupos.items():
            contagem = Counter(grupo.values())
            if len(grupo) < 20 or sum(n >= 3 for n in contagem.values()) < 2:
                continue
            novos[campo] = Vizinhos(grupo, campo)
        self.modelos = novos
        self.totais = {k:len(grupos[k]) for k in avaliacoes.CLASSES}
        self.versao += 1
        return "\n".join(f"{k} · {n} exemplos · " + ("Treinado" if k in novos else "Aguardando dados")
                         for k,n in self.totais.items())

    def sugerir(self, vetor, campos=None):
        if vetor is None:
            return {}
        return {campo: modelo.prever(vetor) for campo, modelo in self.modelos.items()
                if campos is None or campo in campos}
