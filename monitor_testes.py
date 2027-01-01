"""Capturas locais da prévia, independentes da base de treinamento."""
from datetime import datetime
from math import ceil
from pathlib import Path
from unicodedata import normalize

import cv2 as cv


PASTA = Path(__file__).resolve().parent / "prints_testes"
OPCOES = {
    "Gráfico": ("BOM", "MÉDIO", "RUIM"),
    "Tendência": ("ALTA", "BAIXA", "LATERAL", "TRANSIÇÃO", "INDEFINIDA", "SEM DADOS"),
    "Região": ("SUPORTE", "RESISTÊNCIA", "LTA", "LTB"),
}
LIMITE = 30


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

    def observar(self, agora, valores, continuo, renderizar):
        if not self.ativo:
            return
        # Uma nova ocorrência não antecipa o prazo da última captura.
        if not continuo or (self.ultimo is not None and agora-self.ultimo > 3):
            self.interromper()
        self.ultimo = agora
        if not all(valores.get(campo) in aceitos for campo, aceitos in self.filtros.items()):
            self.registrado = False
            return
        if self.registrado or self.restante:
            return
        instante = datetime.now()
        imagem = renderizar()
        rodape = cv.copyMakeBorder(imagem, 0, 68, 0, 0, cv.BORDER_CONSTANT, value=(36,24,16))
        tempo = f"Intervalo {self.intervalo//60}:{self.intervalo%60:02d}" if self.intervalo else "Por ocorrencia"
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
        dados = cv.imencode(".png", rodape)[1]
        with (self.pasta / nome).open("xb") as arquivo:
            arquivo.write(dados.tobytes())
        self.total += 1
        self.proxima = agora + self.intervalo
        self.registrado = self.intervalo == 0
        if self.total >= LIMITE:
            self.ativo = False
            self.interromper()
