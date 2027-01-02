"""Captura de uma instância da IQ Option sem depender da posição na tela."""
import ctypes as ct
from ctypes import wintypes as wt
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter


@dataclass(frozen=True)
class Janela:
    hwnd: int
    pid: int
    titulo: str

    @property
    def nome(self):
        return f"IQ Option · {self.hwnd}"

    def verificar(self):
        if _pid(self.hwnd) != self.pid:
            raise RuntimeError("A janela selecionada foi fechada. Escolha outra janela.")

    def minimizada(self):
        return bool(ct.windll.user32.IsIconic(wt.HWND(self.hwnd)))

    def mostrar(self):
        self.verificar()
        win = ct.windll.user32
        if self.minimizada():
            win.ShowWindow(wt.HWND(self.hwnd), 9)
        win.SetForegroundWindow(wt.HWND(self.hwnd))


def _pid(hwnd):
    pid = wt.DWORD()
    ct.windll.user32.GetWindowThreadProcessId(wt.HWND(hwnd), ct.byref(pid))
    return pid.value


def _plataforma(pid):
    kernel = ct.windll.kernel32
    kernel.OpenProcess.restype = wt.HANDLE
    processo = kernel.OpenProcess(0x1000, False, pid)
    if not processo:
        return False
    try:
        caminho = ct.create_unicode_buffer(1024)
        tamanho = wt.DWORD(len(caminho))
        if not kernel.QueryFullProcessImageNameW(wt.HANDLE(processo), 0, caminho, ct.byref(tamanho)):
            return False
        return Path(caminho.value).name.lower() == "iq option.exe"
    finally:
        kernel.CloseHandle(wt.HANDLE(processo))


def listar_janelas():
    win = ct.windll.user32
    resultado = []

    @ct.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def visitar(hwnd, _):
        h = wt.HWND(hwnd)
        if win.IsWindowVisible(h) and win.GetWindowTextLengthW(h):
            pid = _pid(hwnd)
            if _plataforma(pid):
                titulo = ct.create_unicode_buffer(256)
                win.GetWindowTextW(h, titulo, len(titulo))
                resultado.append(Janela(hwnd, pid, titulo.value))
        return True

    win.EnumWindows(visitar, 0)
    return sorted(resultado, key=lambda j: j.hwnd)


class CapturaJanela:
    """O quadro mais recente e uma amostra anterior para confirmar o marcador M1."""
    monitores = ()
    amostra_anterior = None

    def __init__(self, janela):
        from windows_capture import WindowsCapture
        janela.verificar()
        self.janela = janela
        self.ultimo_frame = None
        self.pendente = None
        self.encerrada = False
        self.ultima = None
        captura = WindowsCapture(window_hwnd=janela.hwnd, cursor_capture=False,
                                 minimum_update_interval=120)

        @captura.event
        def on_frame_arrived(frame, capture_control):
            agora = perf_counter()
            if self.pendente is None or agora - self.pendente[0] >= .09:
                # Uma única publicação, sem fila nem cadeia de referências antigas.
                anterior = self.pendente[:2] if self.pendente else None
                self.pendente = agora, frame.frame_buffer.copy(), anterior

        @captura.event
        def on_closed():
            self.encerrada = True

        self.controle = captura.start_free_threaded()

    def sem_imagem(self):
        return (self.janela.minimizada() or self.ultima is None
                or perf_counter() - self.ultima > 2)

    def capturar(self, _):
        self.janela.verificar()
        if self.encerrada or self.controle.is_finished():
            raise RuntimeError("A captura da janela foi encerrada. Selecione a janela novamente.")
        quadro = self.pendente
        if self.janela.minimizada() or not quadro or perf_counter()-quadro[0] > 2:
            return None
        if quadro[0] == self.ultima:
            return None
        self.amostra_anterior = None
        anterior = quadro[2] if len(quadro) > 2 else None
        if (anterior and self.ultima is not None and self.ultima < anterior[0] < quadro[0]
                and quadro[0] - anterior[0] <= .4 and anterior[1].shape == quadro[1].shape):
            self.amostra_anterior = anterior[1]
        self.ultima, self.ultimo_frame = quadro[:2]
        return self.ultimo_frame

    def fechar(self):
        if not self.controle.is_finished():
            self.controle.stop()
        self.pendente = self.ultimo_frame = self.amostra_anterior = None
