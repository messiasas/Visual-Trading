from pathlib import Path

import cv2 as cv
import numpy as np

from capture import ScreenCapture
from explorar_numpy import ler_rgb
from main import selecionar_monitor, selecionar_regiao


def analisar_cor(imagem, x, y, tolerancia):
    if not 0 <= tolerancia <= 255:
        raise ValueError("A tolerância deve estar entre 0 e 255.")
    rgb = ler_rgb(imagem, x, y)
    # O OpenCV usa a ordem BGR. Limite cada canal sem estourar o intervalo.
    minimo = tuple(max(0, canal - tolerancia) for canal in reversed(rgb))
    maximo = tuple(min(255, canal + tolerancia) for canal in reversed(rgb))
    mascara = cv.inRange(imagem, minimo, maximo)
    contornos, _ = cv.findContours(mascara, cv.RETR_LIST, cv.CHAIN_APPROX_SIMPLE)
    marcada = imagem.copy()
    cv.drawContours(marcada, contornos, -1, (0, 0, 0), 3)
    cv.drawContours(marcada, contornos, -1, (0, 255, 255), 1)
    return rgb, mascara, marcada, len(contornos)


def salvar_png(caminho, imagem):
    if not cv.imwrite(str(caminho), imagem):
        raise OSError(f"Não foi possível salvar {caminho}")


def main():
    with ScreenCapture() as tela:
        monitores = tela.monitores
        if not monitores:
            print("Nenhum monitor encontrado.")
            return
        regiao = selecionar_regiao(selecionar_monitor(monitores))
        imagem = cv.cvtColor(np.asarray(tela.capturar(regiao)), cv.COLOR_BGRA2BGR)

    pasta = Path(__file__).with_name("resultado_opencv")
    pasta.mkdir(exist_ok=True)
    salvar_png(pasta / "original.png", imagem)
    altura, largura = imagem.shape[:2]
    print(f"Captura salva em {pasta / 'original.png'}")
    print(f"X de 0 a {largura - 1} | Y de 0 a {altura - 1} | Origem no canto superior esquerdo.")
    print("A tolerância vale para cada canal RGB. Use 0 para a cor exata.")
    while True:
        entrada = input("X Y tolerância [Enter para sair]: ").strip()
        if not entrada:
            return
        try:
            x, y, tolerancia = map(int, entrada.split())
        except ValueError:
            print("Digite três inteiros. Exemplo: 0 0 10")
            continue
        try:
            rgb, mascara, marcada, total = analisar_cor(imagem, x, y, tolerancia)
        except ValueError as erro:
            print(erro)
            continue
        salvar_png(pasta / "mascara.png", mascara)
        salvar_png(pasta / "contornos.png", marcada)
        print(f"RGB {rgb} | Pixels selecionados: {cv.countNonZero(mascara)} | Contornos: {total}")
        print(f"Máscara e contornos atualizados em {pasta}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, cv.error) as erro:
        print(f"Erro ao processar a imagem: {erro}")
