from pathlib import Path

from capture import ScreenCapture


def selecionar_monitor(monitores):
    principal = 1
    print("Monitores disponíveis:")
    for numero, monitor in enumerate(monitores, start=1):
        destaque = ""
        if monitor.get("is_primary"):
            principal = numero
            destaque = " (principal)"
        print(
            f"{numero}{destaque} - {monitor['width']} x {monitor['height']} "
            f"| posição ({monitor['left']}, {monitor['top']})"
        )

    while True:
        entrada = input(f"Escolha o monitor [Enter para {principal}]: ").strip()
        if not entrada:
            return monitores[principal - 1]
        for numero, monitor in enumerate(monitores, start=1):
            if entrada == str(numero):
                return monitor
        print("Opção inválida. Digite um número da lista.")


def selecionar_regiao(monitor):
    print("Use pixels a partir do canto superior esquerdo do monitor escolhido.")
    while True:
        entrada = input("X Y largura altura [Enter para tela inteira]: ").strip()
        if not entrada:
            return monitor
        try:
            x, y, largura, altura = map(int, entrada.split())
        except ValueError:
            print("Digite quatro números inteiros separados por espaços. Exemplo: 100 50 800 600")
            continue

        try:
            return ScreenCapture.regiao(monitor, x, y, largura, altura)
        except ValueError as erro:
            print(erro)


def selecionar_modo_continuo():
    while True:
        resposta = input("Captura contínua? [s/N]: ").strip().lower()
        if resposta in ("", "n", "não", "nao"):
            return False
        if resposta in ("s", "sim"):
            return True
        print("Digite s ou n.")


def selecionar_fps():
    while True:
        entrada = input("FPS desejado [Enter para 1]: ").strip()
        try:
            fps = int(entrada or "1")
            if fps > 0:
                return fps
        except ValueError:
            pass
        print("Digite um número inteiro maior que zero.")


def executar_continua(tela, regiao, destino, fps):
    print(f"Atualizando {destino} com meta de {fps} FPS. Pressione Ctrl+C para parar.")
    for total, imagem in enumerate(tela.capturar_continuamente(regiao, fps), start=1):
        tela.salvar_png(imagem, destino)
        taxa = "---" if tela.fps_real is None else f"{tela.fps_real:.2f}"
        print(
            f"\rCapturas salvas: {total} | FPS real: {taxa:>6} "
            f"| Captura: {tela.tempo_captura_ms:6.2f} ms",
            end="", flush=True,
        )


def main():
    destino = Path(__file__).with_name("captura.png")
    with ScreenCapture() as tela:
        monitores = tela.monitores
        if not monitores:
            print("Nenhum monitor encontrado.")
            return
        monitor = selecionar_monitor(monitores)
        regiao = selecionar_regiao(monitor)
        try:
            if selecionar_modo_continuo():
                executar_continua(tela, regiao, destino, selecionar_fps())
            else:
                tela.salvar_png(tela.capturar(regiao), destino)
                print(f"Captura salva em {destino} ({regiao['width']} x {regiao['height']})")
        except KeyboardInterrupt:
            print("\nCaptura encerrada.")
        except PermissionError:
            print(f"\nSem acesso para atualizar {destino}. Feche o arquivo e tente novamente.")


if __name__ == "__main__":
    import sys

    if "--terminal" in sys.argv:
        main()
    else:
        from interface import iniciar

        iniciar()
