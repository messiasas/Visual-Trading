"""Identificação relativa à sessão de monitoramento M1."""

from datetime import datetime, timedelta
from statistics import median
from uuid import uuid4

from models.candle import Candle


class IdentificadoresM1:
    def __init__(self):
        self.sessao = uuid4().hex
        self.abertura_atual: datetime | None = None

    def identificar(self, candle: Candle, coluna: int, viradas: int) -> Candle:
        abertura = fechamento = None
        if self.abertura_atual is not None:
            abertura = self.abertura_atual - timedelta(minutes=viradas - coluna)
            if coluna < viradas:
                fechamento = abertura + timedelta(minutes=1)
        return candle._replace(identificador=self.id_coluna(coluna),
                               horario_abertura=abertura, horario_fechamento=fechamento)

    def id_coluna(self, coluna: int) -> str:
        # Zero é o primeiro candle em formação. Os anteriores já estavam na tela.
        numero = f"H{-coluna:03d}" if coluna < 0 else f"{coluna + 1:03d}"
        return f"{self.sessao}:{numero}"

    def atribuir(self, leituras: list[Candle], ativo, viradas: int) -> list[Candle]:
        if not ativo or len(leituras) < 3:
            return leituras
        x, _, largura = ativo
        centros = [c.caixa[0] + c.caixa[2] / 2 for c in leituras]
        distancias = [b - a for a, b in zip(centros, centros[1:])]
        vizinhas = [d for d in distancias if .9 * largura <= d <= 1.95 * largura]
        if not vizinhas:
            return leituras
        passo = median(vizinhas)
        # Contar colunas, inclusive lacunas deixadas por falhas de reconhecimento.
        # A posição absoluta da janela e a cor da vela não entram no ID.
        resultado = []
        indice = None
        coluna = viradas
        direita = x
        for candle, centro in zip(reversed(leituras), reversed(centros)):
            distancia = (direita - centro) / passo
            salto = round(distancia)
            if salto < 0 or abs(distancia - salto) > .42:
                resultado.append(candle)
                continue
            if indice is not None and salto == 0:
                # O ponto luminoso do preço pode aparecer como um segundo corpo.
                anterior = resultado[indice]
                if abs(candle.caixa[2] - largura) >= abs(anterior.caixa[2] - largura):
                    resultado.append(candle)
                    continue
                resultado[indice] = anterior._replace(identificador=None, horario_abertura=None,
                                                      horario_fechamento=None)
            coluna -= salto
            direita = centro
            indice = len(resultado)
            resultado.append(self.identificar(candle, coluna, viradas))
        return resultado[::-1]
