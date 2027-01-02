"""Capturas locais da prévia, independentes da base de treinamento."""
from datetime import datetime
from math import ceil
from pathlib import Path
from unicodedata import normalize

import cv2 as cv
import json
import struct
import zlib
from analysis.padroes import PADROES


PASTA = Path(__file__).resolve().parent / "prints_testes"
BASICAS = {
    "Gráfico": ("BOM", "MÉDIO", "RUIM"),
    "Tendência": ("ALTA", "BAIXA", "LATERAL", "TRANSIÇÃO", "INDEFINIDA", "SEM DADOS"),
    "Região": ("SUPORTE", "RESISTÊNCIA", "LTA", "LTB", "RRC"),
}
OPCOES = {
    **BASICAS,
    "Candle": PADROES,
    "Cor": ("Verde", "Vermelho"),
    "Qualidade": ("Favorável", "Aguardar", "Contrário"),
    "Preenchimento": ("Sem toque", "Só pavio", "Corpo na faixa", "Rompimento"),
    "Espaço": ("Livre", "Obstáculo", "Indefinido"),
    "Força da região": ("FORTE", "MÉDIA", "FRACA"),
    "Fluxo": ("Pouco fluxo", "Exaustão", "Ganhando força", "Fluxo aumentando", "Muito fluxo", "Forte"),
    "Movimento": ("Força", "Impulsão", "Exaustão"),
    "Gap de medida": ("Alta", "Baixa"),
    "Confluência": ("Sim", "Não"),
    "Entrada": ("COMPRA", "VENDA", "AGUARDAR"),
}
LIMITE = 30


def destacar_padrao(imagem, velas, padrao, transformacao, ativo):
    """Projeta a formação fechada na escala atual do print, sem incluir o M1 aberto."""
    if padrao.nome == "Sem padrão" or len(velas) < padrao.tamanho:
        return
    grupo = velas[-padrao.tamanho:]
    dx, escala, dy = transformacao
    altura, largura = imagem.shape[:2]
    x, _, w = ativo
    esquerda = max(1, round(grupo[0].caixa[0]+dx)-2)
    ultimo_x, _, corpo, _ = grupo[-1].caixa
    direita = min(largura-2, round(x-w/2)-2, round(ultimo_x+corpo+dx)+1)
    topo = max(1, round(min(c.maxima for c in grupo)*escala+dy)-5)
    base = min(altura-2, round(max(c.minima for c in grupo)*escala+dy)+5)
    if direita <= esquerda or base <= topo:
        return
    cor = (218, 104, 255)
    cv.rectangle(imagem, (esquerda, topo), (direita, base), cor, 2)
    texto = normalize("NFKD", padrao.nome).encode("ascii", "ignore").decode()
    fonte = cv.FONT_HERSHEY_SIMPLEX
    tamanho = cv.getTextSize(texto, fonte, .55, 1)[0][0] + 16
    # Posicionar à esquerda para deixar a legenda de entrada livre.
    a = max(0, direita-tamanho)
    b = base+5 if base+33 < altura else max(0, topo-33)
    cv.rectangle(imagem, (a,b), (a+tamanho,b+27), (42,24,43), -1)
    cv.rectangle(imagem, (a,b), (a+tamanho,b+27), cor, 1)
    cv.putText(imagem, texto, (a+8,b+19), fonte, .55, (255,255,255), 1, cv.LINE_AA)


def incluir_dados(png, dados):
    """Metadados locais no PNG, sem arquivo auxiliar ou dependência de OCR."""
    texto = b"VisualTrading\0" + json.dumps(dados, allow_nan=False).encode("ascii")
    bloco = b"tEXt" + texto
    return (png[:33] + struct.pack(">I", len(texto)) + bloco
            + struct.pack(">I", zlib.crc32(bloco)) + png[33:])


def ler_dados(png):
    if not png.startswith(b"tEXtVisualTrading\0", 37):
        return {}
    fim = 41 + int.from_bytes(png[33:37], "big")
    if fim > min(len(png)-4, 100000) or zlib.crc32(png[37:fim]) != int.from_bytes(png[fim:fim+4],"big"):
        return {}
    dados = json.loads(png[41:fim].split(b"\0",1)[1])
    return dados if isinstance(dados, dict) else {}


class MonitorTestes:
    def __init__(self):
        self.filtros = {}
        self.intervalo = 0
        self.proxima = None
        self.total = 0
        self.ativo = False
        self.pasta = None
        self.interromper()

    def interromper(self):
        self.registrado = False
        self.ultimo = None
        self.ocorrencia = None

    def iniciar(self, filtros, intervalo=0):
        if not isinstance(intervalo, int) or intervalo < 0:
            raise ValueError("Use um número inteiro de segundos a partir de zero.")
        self.intervalo = intervalo
        self.proxima = None
        self.filtros = {k: set(filtros[k]) for k in OPCOES if filtros.get(k)}
        self.interromper()
        self.total = 0
        self.pasta = PASTA / datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
        self.ativo = bool(self.filtros)

    @property
    def restante(self):
        if self.proxima is None or self.ultimo is None:
            return 0
        return max(0, ceil(self.proxima - self.ultimo))

    def observar(self, agora, valores, continuo, renderizar, *, medidas=None, ocorrencia=None):
        if not self.ativo:
            return
        # Uma nova ocorrência não antecipa o prazo da última captura.
        if not continuo or (self.ultimo is not None and agora-self.ultimo > 3):
            self.interromper()
        self.ultimo = agora
        if ocorrencia != self.ocorrencia and ("Entrada" in self.filtros or "Candle" in self.filtros):
            self.registrado = False
        self.ocorrencia = ocorrencia
        if not all(valores.get(campo) in aceitos for campo, aceitos in self.filtros.items()):
            self.registrado = False
            return
        if self.registrado or self.restante:
            return
        instante = datetime.now()
        imagem = renderizar()
        rodape = cv.copyMakeBorder(imagem, 0, 68, 0, 0, cv.BORDER_CONSTANT, value=(36,24,16))
        tempo = f"Intervalo {self.intervalo//60}:{self.intervalo%60:02d}" if self.intervalo else "Por ocorrencia"
        basicos = "  |  ".join(f"{k}: {v or '-'}" for k,v in valores.items()
                               if k in BASICAS or k in ("Entrada","Janela"))
        extras = "  |  ".join(f"{k}: {v}" for k,v in valores.items()
                             if v and k not in BASICAS and k not in ("Entrada","Janela"))
        linhas = [basicos + f"  |  {instante:%d/%m/%Y %H:%M:%S}  |  {tempo}", extras or ", ".join(self.filtros)]
        antigo = "Candle" not in valores and medidas is None
        if antigo:
            linhas = ["    |    ".join(f"{k}: {v or '-'}" for k,v in valores.items()),
                      f"{instante:%d/%m/%Y %H:%M:%S}    |    {tempo}    |    {', '.join(self.filtros)}"]
        for i, linha in enumerate(linhas):
            texto = normalize("NFKD", linha).encode("ascii", "ignore").decode()
            escala = min(.62, (imagem.shape[1]-24)/max(1, cv.getTextSize(
                texto, cv.FONT_HERSHEY_SIMPLEX, 1, 1)[0][0]))
            cv.putText(rodape, texto, (12, imagem.shape[0]+25+i*29), cv.FONT_HERSHEY_SIMPLEX,
                       escala, (255,217,117) if i else (255,255,255), 1, cv.LINE_AA)
        nome = f"{self.total+1:02d}_{instante:%H-%M-%S}_{'_'.join(self.filtros)}.png"
        self.pasta.mkdir(parents=True, exist_ok=True)
        dados = cv.imencode(".png", rodape)[1].tobytes()
        if not antigo:
            dados = incluir_dados(dados, dict(painel=valores, medidas=medidas, filtros=list(self.filtros)))
        with (self.pasta / nome).open("xb") as arquivo:
            arquivo.write(dados)
        self.total += 1
        self.proxima = agora + self.intervalo
        self.registrado = self.intervalo == 0
        if self.total >= LIMITE:
            self.ativo = False
            self.interromper()
