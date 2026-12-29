from pathlib import Path

import numpy as np
from mss.tools import to_png

from capture import ScreenCapture
from main import selecionar_monitor, selecionar_regiao


def ler_rgb(imagem, x, y):
    altura, largura = imagem.shape[:2]
    if not (0 <= x < largura and 0 <= y < altura):
        raise ValueError(f"Use X de 0 a {largura - 1} e Y de 0 a {altura - 1}.")
    # O MSS fornece os canais na ordem azul, verde, vermelho e um byte extra.
    return imagem[y, x, 2::-1].tolist()


def salvar_edicao(imagem, destino):
    altura, largura = imagem.shape[:2]
    rgb = imagem[:, :, 2::-1].tobytes()
    to_png(rgb, (largura, altura), output=str(destino))


def analisar_imagem(frame):
    imagem = np.asarray(frame).copy()
    destino = Path(__file__).with_name("captura_editada.png")
    altura, largura = imagem.shape[:2]
    x, y = largura // 2, altura // 2
    rgb = ler_rgb(imagem, x, y)

    print(f"Formato (altura, largura, canais): {imagem.shape}")
    print(f"Tipo dos valores: {imagem.dtype}")
    print(f"Total de pixels: {altura * largura}")
    print(f"Pixel central da região (x={x}, y={y}): RGB {rgb}")
    print("Consulte a mesma captura a partir do canto superior esquerdo (0, 0).")
    print(f"X de 0 a {largura - 1} | Y de 0 a {altura - 1}")
    print("Consultar: X Y | Alterar e salvar: X Y R G B (cores de 0 a 255)")
    while True:
        entrada = input("X Y [R G B] [Enter para sair]: ").strip()
        if not entrada:
            return
        try:
            x, y, *cor = map(int, entrada.split())
            if len(cor) not in (0, 3):
                raise ValueError
        except ValueError:
            print("Use dois ou cinco números inteiros. Exemplo: 0 0 ou 0 0 255 0 0")
            continue
        try:
            rgb = ler_rgb(imagem, x, y)
        except ValueError as erro:
            print(erro)
            continue
        if not cor:
            print(f"Pixel (x={x}, y={y}): RGB {rgb}")
            continue
        if not all(0 <= valor <= 255 for valor in cor):
            print("Cada componente RGB deve estar entre 0 e 255.")
            continue
        imagem[y, x, 2::-1] = cor
        try:
            salvar_edicao(imagem, destino)
        except OSError as erro:
            imagem[y, x, 2::-1] = rgb
            print(f"Não foi possível salvar a alteração: {erro}")
            continue
        print(f"Pixel (x={x}, y={y}): RGB {rgb} -> {cor}")
        print(f"Imagem salva em {destino}")


def main():
    with ScreenCapture() as tela:
        monitores = tela.monitores
        if not monitores:
            print("Nenhum monitor encontrado.")
            return
        monitor = selecionar_monitor(monitores)
        regiao = selecionar_regiao(monitor)
        analisar_imagem(tela.capturar(regiao))


if __name__ == "__main__":
    main()
