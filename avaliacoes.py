"""Avaliações manuais das prévias de Testes, sem redetectar candles sobre desenhos."""
from collections import Counter
from datetime import datetime
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import normalize

import cv2 as cv
import numpy as np

import coleta
import monitor_testes

BASE = coleta.BASE.parent / "avaliacoes"
CLASSES = dict(monitor_testes.BASICAS, Candle=monitor_testes.OPCOES["Candle"])
CLASSES["Região"] += ("SEM REGIÃO",)
MOTIVOS = {
    "Candle": {"Formação": {
        "cor": "Cor inadequada", "pavio": "Proporção do pavio",
        "corpo": "Corpo fora do padrão", "sequencia": "Sequência incorreta",
        "contexto": "Posição no movimento", "confirmado": "Padrão confirmado"}},
    "Gráfico": coleta.MOTIVOS,
    "Tendência": {
        "Topos e fundos": {
            "ascendentes": "Topos e fundos ascendentes",
            "descendentes": "Topos e fundos descendentes",
            "lateral": "Oscilação entre limites",
            "conflito": "Topos e fundos conflitantes",
            "poucos_pivos": "Poucos pivôs confirmados",
        },
        "Movimento recente": {
            "canal": "Canal respeitado",
            "correcao": "Correção sem perder a estrutura",
            "rompimento": "Rompimento com fechamento",
            "reteste": "Reteste confirmou a mudança",
            "pausa": "Ainda sem confirmação",
            "atraso": "Direção antiga mantida demais",
            "precoce": "Mudança indicada cedo demais",
        },
    },
    "Região": {
        "Contatos": {
            "alinhados": "Bordas dos corpos alinhadas",
            "dispersos": "Corpos pouco alinhados",
            "espacados": "Toques bem espaçados",
            "insuficientes": "Poucos toques independentes",
            "pavios": "Apenas pavios tocam o nível",
            "diagonal": "Diagonal respeitada",
        },
        "Escolha do nível": {
            "reacao": "Preço reagiu ao nível",
            "cortes": "Corpos atravessam a faixa",
            "rompida": "Fechou além do nível",
            "distante": "Nível muito distante",
            "outra": "Outra região mais relevante",
            "favor": "A favor da tendência",
            "contra": "Contra a tendência",
        },
    },
}


@lru_cache(maxsize=1)
def modelos():
    # Mesmo desenho do MonitorTestes. Só aceitar correspondência exata.
    padroes = []
    for itens in product(*(v + (None,) for v in monitor_testes.BASICAS.values())):
        valores = dict(zip(CLASSES, itens))
        linha = "    |    ".join(f"{k}: {v or '-'}" for k, v in valores.items())
        texto = normalize("NFKD", linha).encode("ascii", "ignore").decode()
        largura = cv.getTextSize(texto, cv.FONT_HERSHEY_SIMPLEX, .62, 1)[0][0]
        faixa = np.full((34, largura + 18, 3), (36, 24, 16), np.uint8)
        cv.putText(faixa, texto, (12, 25), cv.FONT_HERSHEY_SIMPLEX, .62,
                   (255, 255, 255), 1, cv.LINE_AA)
        padroes.append((faixa, valores))
    return padroes


def leitura(imagem):
    for faixa, valores in modelos():
        if np.array_equal(imagem[-68:-34, :faixa.shape[1]], faixa):
            return valores
    return {}


def listar():
    return sorted(monitor_testes.PASTA.rglob("*.png"), reverse=True)


def abrir(caminho):
    png = caminho.read_bytes()
    imagem = cv.imdecode(np.frombuffer(png, np.uint8), cv.IMREAD_COLOR) if png else None
    if imagem is None:
        raise ValueError("Print ilegível.")
    chave = sha256(png).hexdigest()
    arquivo = BASE / chave / "dados.json"
    anterior = json.loads(arquivo.read_text(encoding="utf8")) if arquivo.exists() else {}
    if not isinstance(anterior, dict) or anterior.get("id", chave) != chave:
        raise ValueError("Registro inválido.")
    meta = monitor_testes.ler_dados(png)
    painel = ({k:v for k,v in meta["painel"].items() if k in CLASSES}
              if isinstance(meta.get("painel"), dict) else leitura(imagem))
    dados = dict(id=chave, origem=caminho.relative_to(monitor_testes.PASTA).as_posix(),
                 largura=imagem.shape[1], altura=imagem.shape[0], painel=painel,
                 medidas=meta.get("medidas"),
                 avaliacoes=anterior.get("avaliacoes", {}))
    validar(dados)
    return imagem, png, dados


def validar(dados):
    if not isinstance(dados["avaliacoes"], dict):
        raise ValueError("Avaliações inválidas.")
    for campo, item in dados["avaliacoes"].items():
        if not isinstance(item, dict) or item.get("classe") not in CLASSES.get(campo, ()):
            raise ValueError("Classificação inválida.")
        codigos = {k for grupo in MOTIVOS[campo].values() for k in grupo}
        if (not isinstance(item.get("motivos"), list)
                or any(m not in codigos for m in item["motivos"])
                or not isinstance(item.get("nota"), str)):
            raise ValueError("Justificativa inválida.")
        ponto = item.get("ponto_px")
        if ponto is not None and (campo != "Região" or item["classe"] == "SEM REGIÃO"
                or not isinstance(ponto, list) or len(ponto) != 2
                or not all(isinstance(n, int) and 0 <= n < limite
                           for n, limite in zip(ponto, (dados["largura"], dados["altura"]-68)))):
            raise ValueError("Posição da região inválida.")


def salvar(png, dados):
    validar(dados)
    if not dados["avaliacoes"] or sha256(png).hexdigest() != dados["id"]:
        raise ValueError("Selecione pelo menos uma classificação para este print.")
    pasta = BASE / dados["id"]
    pasta.mkdir(parents=True, exist_ok=True)
    registro = dict(dados, versao=1, salvo_em=datetime.now().astimezone().isoformat())
    with TemporaryDirectory(dir=pasta) as tmp:
        foto = Path(tmp) / "print.png"
        if not (pasta / foto.name).exists():
            foto.write_bytes(png)
            foto.replace(pasta / foto.name)
        arquivo = Path(tmp) / "dados.json"
        arquivo.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf8")
        arquivo.replace(pasta / arquivo.name)


def resumo():
    totais = {campo: Counter() for campo in CLASSES}
    motivos = {campo: Counter() for campo in CLASSES}
    invalidos = 0
    for arquivo in BASE.glob("*/dados.json"):
        try:
            dados = json.loads(arquivo.read_text(encoding="utf8"))
            validar(dados)
            painel = dados["painel"]
            if not isinstance(painel, dict):
                raise ValueError
        except (OSError, KeyError, ValueError, TypeError):
            invalidos += 1
            continue
        for campo, item in dados["avaliacoes"].items():
            if campo not in painel:
                totais[campo]["sem leitura"] += 1
                continue
            original = painel[campo]
            if campo == "Região" and original is None:
                original = "SEM REGIÃO"
            if original == item["classe"]:
                totais[campo]["iguais"] += 1
            else:
                totais[campo]["diferentes"] += 1
                motivos[campo].update(item["motivos"])
    linhas = []
    for campo, contagem in totais.items():
        linhas.append(f"{campo} · Iguais {contagem['iguais']} · Diferentes {contagem['diferentes']}"
                      f" · {contagem['sem leitura']} sem leitura")
        nomes = {k: v for grupo in MOTIVOS[campo].values() for k, v in grupo.items()}
        linhas.extend(f"   {nomes[m]} ({n})" for m, n in motivos[campo].most_common(3))
    if invalidos:
        linhas.append(f"Registros ilegíveis ignorados · {invalidos}")
    return "\n".join(linhas)
