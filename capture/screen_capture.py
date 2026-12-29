from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter, sleep

from mss import MSS
from mss.tools import to_png


class ScreenCapture:
    """Captura de tela com MSS. Use com 'with ScreenCapture() as tela'."""

    def __init__(self):
        self._mss = MSS()
        self.ultimo_frame = None
        self.tempo_captura_ms = 0.0
        self.fps_real = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._mss.close()

    @property
    def monitores(self):
        return self._mss.monitors[1:]  # O índice 0 reúne todas as telas.

    @staticmethod
    def regiao(monitor, x, y, largura, altura):
        if x < 0 or y < 0 or largura <= 0 or altura <= 0:
            raise ValueError("X e Y devem ser zero ou maiores. Largura e altura devem ser positivas.")
        if x + largura > monitor["width"] or y + altura > monitor["height"]:
            raise ValueError(f"A região ultrapassa os limites de {monitor['width']} x {monitor['height']}.")

        return {
            "left": monitor["left"] + x,
            "top": monitor["top"] + y,
            "width": largura,
            "height": altura,
        }

    def capturar(self, regiao):
        inicio = perf_counter()
        self.ultimo_frame = self._mss.grab(regiao)
        self.tempo_captura_ms = (perf_counter() - inicio) * 1000
        return self.ultimo_frame

    @staticmethod
    def salvar_png(imagem, destino):
        destino = Path(destino)
        png = to_png(imagem.rgb, imagem.size)
        # Só substitui a captura anterior depois de gravar o PNG completo.
        with NamedTemporaryFile(dir=destino.parent, delete_on_close=False) as arquivo:
            arquivo.write(png)
            arquivo.close()
            Path(arquivo.name).replace(destino)

    def capturar_continuamente(self, regiao, fps=1):
        """Entrega cada imagem e inclui o tempo de uso dela no controle de FPS."""
        if fps <= 0:
            raise ValueError("O FPS deve ser positivo.")
        self.fps_real = None
        intervalo = 1 / fps
        total = 0
        ultimo_total = 0
        ultima_medicao = perf_counter()
        while True:
            inicio = perf_counter()
            yield self.capturar(regiao)
            total += 1

            restante = intervalo - (perf_counter() - inicio)
            if restante > 0:
                sleep(restante)

            agora = perf_counter()
            duracao = agora - ultima_medicao
            if duracao >= 1:
                self.fps_real = (total - ultimo_total) / duracao
                ultima_medicao = agora
                ultimo_total = total
