"""Coleta local de exemplos pareados. Coordenadas relativas ao PNG salvo."""
from dataclasses import asdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from statistics import median, mean, pstdev
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np

from analysis.linhas import identificar_linhas
from analysis.pivos import identificar_pivos, tendencia_m1
from analysis.zones import centro, zonas
from vision.chart_tracker import analisar_monitor

BASE = Path(__file__).resolve().parent / "treinamento" / "graficos"
CLASSES = ("BOM", "MEDIO", "RUIM")
MOTIVOS = {
    "Candles": {
        "corpos_regulares": "Corpos regulares",
        "corpos_irregulares": "Corpos irregulares",
        "pavios_curtos": "Pavios curtos",
        "excesso_pavios": "Excesso de pavios",
        "indecisao": "Muitos candles de indecisão",
    },
    "Suportes e resistências": {
        "regioes_claras": "Regiões claras",
        "regioes_confusas": "Regiões confusas",
        "regioes_respeitadas": "Regiões respeitadas",
        "cortes_corpos": "Corpos cruzam os níveis",
    },
    "Movimento": {
        "lta_respeitada": "LTA respeitada",
        "ltb_respeitada": "LTB respeitada",
        "linha_rompida": "Linha de tendência rompida",
        "lateral_organizado": "Lateralização organizada",
        "transicao": "Mudança gradual de qualidade",
        "mudanca_brusca": "Mudança brusca",
    },
}


def validar_motivos(selecao):
    opcoes = [codigo for grupo in MOTIVOS.values() for codigo in grupo]
    if set(selecao).difference(opcoes):
        raise ValueError("Motivo desconhecido.")
    return [codigo for codigo in opcoes if codigo in selecao]


def medidas(velas):
    alturas = [c.caixa[3] for c in velas]
    corpos = [c.altura_corpo for c in velas]
    h = median(alturas)
    return dict(quantidade=len(velas), altura_mediana_px=h, corpo_mediano_px=median(corpos),
                variacao_altura=pstdev(alturas)/mean(alturas),
                variacao_corpo=pstdev(corpos)/max(1, mean(corpos)),
                fracao_regulares=mean(.5*h <= a <= 1.5*h for a in alturas),
                fracao_alta=mean(int(c.alta) for c in velas),
                pavio_superior_medio=mean(c.proporcao_pavio_superior for c in velas),
                pavio_inferior_medio=mean(c.proporcao_pavio_inferior for c in velas),
                deslocamento_relativo=(velas[0].abertura-velas[-1].fechamento)/h)


def preparar(frame, leituras, ativo=None, eixo=None, origem="monitor", instante=None):
    if ativo:
        velas = [c for c in leituras if centro(c) < ativo[0] - .7*ativo[2]]
    else:
        velas = leituras[:-1]
    if len(velas) < 30:
        raise ValueError(f"Apenas {len(velas)} candles disponíveis. Mostre pelo menos 30 fechados.")
    velas = velas[-60:]
    x = velas[0].caixa[0]
    direita = max(c.caixa[0]+c.caixa[2] for c in velas)
    margem = round(median(c.caixa[3] for c in velas))
    y = max(0, min(c.maxima for c in velas)-margem)
    base = max(c.minima for c in velas)+1+margem
    imagem = np.asarray(frame)[y:base, x:direita, :3].copy()
    locais, dados = [], []
    for c in velas:
        a, b, w, h = c.caixa
        v = c._replace(caixa=(a-x, b-y, w, h), fechamento=c.fechamento-y)
        locais.append(v)
        preco = eixo.ohlc(c) if eixo is not None else None
        dados.append(dict(caixa=v.caixa, alta=v.alta, abertura=v.abertura, maxima=v.maxima,
                          minima=v.minima, fechamento=v.fechamento, corpo=v.altura_corpo,
                          pavio_superior=v.pavio_superior, pavio_inferior=v.pavio_inferior,
                          preco=preco._asdict() if preco else None))
    pivos = identificar_pivos(locais)
    linhas = identificar_linhas(locais)
    regioes = zonas(locais)
    resumo = dict(suportes=sum(not z.resistencia for z in regioes),
                  resistencias=sum(bool(z.resistencia) for z in regioes),
                  tendencia_pivos=tendencia_m1(locais, pivos),
                  contatos_lta=max((len(l.contatos) for l in linhas if l.tipo=="LTA"), default=0),
                  contatos_ltb=max((len(l.contatos) for l in linhas if l.tipo=="LTB"), default=0))
    return imagem, dict(versao=1, origem=origem, capturado_em=instante, m1_confirmado=bool(ativo),
                        candles_px=dados, estrutura=resumo, regioes=[asdict(z) for z in regioes],
                        linhas=[asdict(l) for l in linhas],
                        janelas={str(n): medidas(locais[-n:]) for n in (10, 30, len(locais))})


def importar(arquivo):
    imagem = cv.imdecode(np.frombuffer(Path(arquivo).read_bytes(), np.uint8), cv.IMREAD_COLOR)
    if imagem is None:
        raise ValueError("Não foi possível ler a imagem.")
    return preparar(imagem, analisar_monitor(imagem)[1], origem="arquivo")


def listar():
    itens = []
    for arquivo in BASE.glob("*/dados.json"):
        try:
            dados = json.loads(arquivo.read_text(encoding="utf8"))
            if dados["classe"] in CLASSES and dados["id"] == arquivo.parent.name:
                itens.append((dados["salvo_em"], dados["id"], dados["classe"]))
        except (OSError, ValueError, TypeError, KeyError):
            continue
    return sorted(itens, reverse=True)


def contagem():
    totais = dict.fromkeys(CLASSES, 0)
    for _, _, classe in listar():
        totais[classe] += 1
    return totais


def _registro(chave):
    if len(chave) != 64 or any(c not in "0123456789abcdef" for c in chave):
        raise ValueError("Identificador inválido.")
    pasta = BASE / chave
    if pasta.resolve().parent != BASE.resolve() or pasta.resolve().name != chave:
        raise ValueError("Pasta de exemplo inválida.")
    dados = json.loads((pasta / "dados.json").read_text(encoding="utf8"))
    if dados.get("id") != chave or dados.get("classe") not in CLASSES:
        raise ValueError("Registro inválido.")
    return pasta, dados


def ler_motivos(chave):
    return _registro(chave)[1].get("motivos", [])


def reclassificar(chave, classe=None, *, motivos=None):
    if classe is not None and classe not in CLASSES:
        raise ValueError("Categoria inválida.")
    pasta, dados = _registro(chave)
    if classe is not None:
        dados["classe"] = classe
    if motivos is not None:
        dados["motivos"] = validar_motivos(motivos)
    with TemporaryDirectory(dir=pasta) as tmp:
        novo = Path(tmp) / "dados.json"
        novo.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf8")
        novo.replace(pasta / "dados.json")


def excluir(chave):
    pasta, _ = _registro(chave)
    lixeira = BASE.parent / "lixeira"
    lixeira.mkdir(exist_ok=True)
    destino = lixeira / (chave + datetime.now().strftime("-%Y%m%d%H%M%S%f"))
    return pasta.rename(destino)


def codificar(imagem):
    png = cv.imencode(".png", imagem)[1].tobytes()
    return sha256(png).hexdigest(), png


def salvar(amostra, classe, pasta=None, *, motivos=()):
    pasta = BASE if pasta is None else pasta
    if classe not in CLASSES:
        raise ValueError("Categoria inválida.")
    imagem, dados = amostra
    chave, png = codificar(imagem)
    destino = pasta / chave
    if destino.exists():
        anterior = json.loads((destino / "dados.json").read_text(encoding="utf8"))
        raise ValueError(f"Este recorte já foi salvo como {anterior['classe']}.")
    pasta.mkdir(parents=True, exist_ok=True)
    registro = dict(dados, classe=classe, motivos=validar_motivos(motivos),
                    id=chave, salvo_em=datetime.now().astimezone().isoformat())
    def converter(v):
        if isinstance(v, np.generic):
            return v.item()
        raise TypeError(type(v).__name__)
    with TemporaryDirectory(dir=pasta, prefix=".coleta-") as tmp:
        par = Path(tmp) / "par"
        par.mkdir()
        (par / "grafico.png").write_bytes(png)
        (par / "dados.json").write_text(json.dumps(registro, ensure_ascii=False, indent=2,
                                                  default=converter, allow_nan=False), encoding="utf8")
        par.rename(destino)
    return destino
