import ctypes
import tkinter as tk
from tkinter import messagebox
from time import perf_counter

import cv2 as cv
import numpy as np

from capture import ScreenCapture
from analysis.support_resistance import MIN_CANDLES
from analysis.zones import AberturaM1, centro, zonas
from vision.chart_tracker import RastreadorM1, analisar_monitor, orientar_zoom


FUNDO = "#101824"
VERDE = "#45e2b1"
FPS = 5


def marcar_monitor(janela, monitor, bordas):
    # Quatro faixas deixam o centro da tela livre. O Windows ignora cliques nelas.
    win = ctypes.windll.user32
    x, y = monitor["left"], monitor["top"]
    w, h = monitor["width"], monitor["height"]
    esp = 4
    for esquerda, topo, largura, altura in (
        (x, y, w, esp), (x, y + h - esp, w, esp),
        (x, y, esp, h), (x + w - esp, y, esp, h),
    ):
        faixa = tk.Toplevel(janela, bg=VERDE)
        bordas.append(faixa)
        faixa.overrideredirect(True)
        faixa.geometry(f"{largura}x{altura}+{esquerda}+{topo}")
        faixa.attributes("-topmost", True)
        faixa.update_idletasks()
        hwnd = win.GetParent(faixa.winfo_id())
        estilo = win.GetWindowLongW(hwnd, -20)
        # WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_NOACTIVATE
        win.SetWindowLongW(hwnd, -20, estilo | 0x80000 | 0x20 | 0x8000000)
        win.SetLayeredWindowAttributes(hwnd, 0, 255, 2)
        win.SetWindowDisplayAffinity(hwnd, 0x11)  # Excluir da captura quando suportado.


class Painel:
    def __init__(self, janela, tela):
        self.janela = janela
        self.tela = tela
        self.bordas = []
        self.agendamento = None
        self.previa = None
        self.sinal = self.rotulo("", 10, VERDE)
        self.contagem = self.rotulo("", 12, VERDE)
        self.zoom = self.rotulo("", 10, "#b9c9db")
        self.status_m1 = self.rotulo("", 10, "#65dafa")
        self.rastreador = RastreadorM1()
        self.ativo = None
        self.abertura = AberturaM1()
        self.aviso_ate = 0
        self.situacao = self.rotulo("", 10, "#ffcb76")
        self.ver = tk.Button(janela, text="Ver detecções", command=self.abrir_previa,
                             bg="#21354b", fg="white", relief="flat", cursor="hand2",
                             font=("Segoe UI", 11), width=20, pady=6)
        janela.title("Visual Trading")
        janela.configure(bg=FUNDO)
        janela.resizable(False, False)
        janela.protocol("WM_DELETE_WINDOW", self.fechar)
        self.rotulo("VISUAL TRADING", 10, VERDE).pack(pady=(24, 4))
        self.titulo = self.rotulo("Selecionar monitor", 19, "white")
        self.titulo.pack()
        self.opcoes = tk.Frame(janela, bg=FUNDO)
        self.opcoes.pack(padx=32, pady=22)
        self.botoes = []
        for numero, monitor in enumerate(tela.monitores, 1):
            self.criar_botao(numero, monitor)
        self.estado = self.rotulo("Escolha uma tela para iniciar" if self.botoes
                                  else "Nenhum monitor encontrado", 10, "#b9c9db")
        self.estado.pack(padx=24, pady=(0, 22))
        self.botao_parar = tk.Button(
            janela, text="Parar", command=self.parar, font=("Segoe UI", 12, "bold"),
            bg="#ff7979", activebackground="#ffaaaa", fg=FUNDO, relief="flat",
            width=18, pady=8, cursor="hand2",
        )

    def rotulo(self, texto, tamanho, cor):
        return tk.Label(self.janela, text=texto, bg=FUNDO, fg=cor,
                        font=("Segoe UI", tamanho, "bold"))

    def criar_botao(self, numero, monitor):
        coluna = tk.Frame(self.opcoes, bg=FUNDO)
        coluna.pack(side="left", padx=10)
        botao = tk.Button(
            coluna, text=str(numero), command=lambda: self.iniciar(numero, monitor),
            font=("Segoe UI", 24, "bold"), width=6, bg="#21354b", fg="white",
            activebackground=VERDE, activeforeground=FUNDO, relief="flat",
            cursor="hand2", highlightthickness=0, bd=0, pady=8,
        )
        botao.pack()
        self.botoes.append(botao)
        tk.Frame(coluna, width=12, height=7, bg="#8396af").pack()
        tk.Frame(coluna, width=52, height=3, bg="#8396af").pack()
        tk.Label(coluna, text=f"{monitor['width']} × {monitor['height']}",
                 bg=FUNDO, fg="#b9c9db", font=("Segoe UI", 10)).pack(pady=(7, 0))

    def iniciar(self, numero, monitor):
        self.monitor = monitor
        self.total = 0
        self.opcoes.pack_forget()
        self.titulo.configure(text=f"Monitorando tela {numero}")
        self.estado.pack_configure(pady=(16, 16))
        self.contagem.pack()
        self.zoom.pack(padx=14, pady=(6, 0))
        self.status_m1.pack(padx=14, pady=(6, 0))
        self.situacao.pack(padx=16, pady=(4, 12))
        self.sinal.pack(pady=(0, 8))
        self.ver.pack(pady=(0, 10))
        self.botao_parar.pack(padx=46, pady=(0, 24))
        marcar_monitor(self.janela, monitor, self.bordas)
        self.capturar()

    def abrir_previa(self):
        if self.previa is not None:
            self.previa.lift()
            return
        self.previa = tk.Toplevel(self.janela, bg=FUNDO)
        self.previa.title("F11 ou duplo clique: tela cheia  |  Esc: sair  |  M1 em ciano  |  Corpos em amarelo  |  Resistência em vermelho  |  Suporte em verde")
        self.tela_cheia = False
        self.previa.bind("<F11>", lambda e: self.definir_tela_cheia(not self.tela_cheia))
        self.previa.bind("<Escape>", lambda e: self.definir_tela_cheia(False))
        self.previa.bind("<Double-Button-1>", lambda e: self.definir_tela_cheia(not self.tela_cheia))
        self.previa.protocol("WM_DELETE_WINDOW", self.fechar_previa)
        self.imagem = tk.Label(self.previa, bg=FUNDO, bd=0)
        self.imagem.pack(expand=True)
        self.previa.update_idletasks()
        win = ctypes.windll.user32
        win.SetWindowDisplayAffinity(win.GetParent(self.previa.winfo_id()), 0x11)
        self.atualizar_previa()

    def definir_tela_cheia(self, ativar):
        if self.tela_cheia == ativar:
            return
        self.tela_cheia = ativar
        self.previa.attributes("-fullscreen", ativar)
        self.previa.update_idletasks()
        self.atualizar_previa()

    def atualizar_previa(self):
        quadro = cv.cvtColor(np.asarray(self.tela.ultimo_frame), cv.COLOR_BGRA2BGR)
        if self.area:
            x, y, direita, base = self.area
            cv.rectangle(quadro, (x, y), (direita-1, base-1), (200, 200, 200), 1)
        for item in self.leituras:
            x, _, w, _ = item.caixa
            y = item.topo_corpo
            cv.rectangle(quadro, (x, y), (x+w-1, y+item.altura_corpo-1), (0, 255, 255), 1)
        altura, largura = quadro.shape[:2]
        if self.tela_cheia:
            escala = min(self.previa.winfo_width() / largura, self.previa.winfo_height() / altura)
        else:
            escala = min(1, 1100 / largura, 650 / altura)
        modo = cv.INTER_AREA if escala < 1 else cv.INTER_LINEAR
        reduzida = cv.resize(quadro, None, fx=escala, fy=escala, interpolation=modo)
        for z in self.zonas:
            cor = (40, 40, 255) if z.resistencia else (60, 255, 30)
            a, b = round(z.inicio * escala), round(z.fim * escala)
            topo, base = round(z.topo * escala), round(z.base * escala)
            faixa = reduzida[topo:base+1, a:b+1]
            if faixa.size:
                cv.addWeighted(faixa, .84, np.full_like(faixa, cor), .16, 0, dst=faixa)
            for y in (topo, base):
                cv.line(reduzida, (a, y), (b, y), cor, 1)
            for x in z.contatos:
                cv.circle(reduzida, (round(x * escala), (topo + base)//2), 2, cor, -1)
            texto = f"{len(z.contatos)} toques / {len(z.reacoes)} testes / max {max(z.reacoes)} px"
            if z.rompida:
                texto += " / rompida"
            pos = (min(a, max(0, reduzida.shape[1]-300)), max(14, topo-5))
            for tinta, esp in [((10, 10, 10), 3), (cor, 1)]:
                cv.putText(reduzida, texto, pos, cv.FONT_HERSHEY_SIMPLEX, .4, tinta, esp, cv.LINE_AA)
        if self.ativo:
            x, y, w = self.ativo
            centro = (round(x * escala), round(y * escala))
            raio = max(7, round(w * escala / 2) + 3)
            cv.circle(reduzida, centro, raio, (255, 220, 50), 2, cv.LINE_AA)
            cv.putText(reduzida, "M1", (centro[0] - 11, centro[1] - raio - 6),
                       cv.FONT_HERSHEY_SIMPLEX, .48, (255, 220, 50), 1, cv.LINE_AA)
        dados = cv.imencode(".ppm", reduzida)[1].tobytes()
        self.foto = tk.PhotoImage(data=dados, format="PPM")
        self.imagem.configure(image=self.foto)

    def fechar_previa(self):
        if self.previa is not None:
            self.previa.destroy()
            self.previa = None
            self.foto = None

    def capturar(self):
        self.agendamento = None
        inicio = perf_counter()
        try:
            frame = self.tela.capturar(self.monitor)
            self.area, self.leituras = analisar_monitor(frame)
            self.ativo = self.rastreador.atualizar(frame, self.area, self.leituras)
            self.status_m1.configure(text="M1 em formação · rastreando" if self.ativo
                                     else "M1 · aguardando referência")
            self.zoom.configure(text=orientar_zoom(self.area, self.leituras))
            fechados = self.leituras[:-1]
            if self.ativo:
                x, _, w = self.ativo
                fechados = [c for c in self.leituras if centro(c) < x - .7 * w]
            self.zonas = zonas(fechados) if len(self.leituras) >= MIN_CANDLES else []
            direcao = None
            if len(self.leituras) >= MIN_CANDLES:
                direcao = self.abertura.atualizar(self.ativo, fechados, inicio)
            if direcao:
                self.aviso_ate = inicio + 4
                padrao = "martelo verde" if direcao == "PUT" else "martelo invertido"
                self.sinal.configure(text=f"Simulação {direcao} · {padrao}\nAbertura M1 detectada",
                                     fg="#ff7979" if direcao == "PUT" else VERDE)
            elif inicio >= self.aviso_ate:
                pronto = self.ativo and len(self.leituras) >= MIN_CANDLES
                self.sinal.configure(text="Simulação · aguardando sinal" if pronto
                                     else "Simulação · aguardando dados", fg=VERDE)
            if len(self.leituras) < MIN_CANDLES:
                self.situacao.configure(text="Quantidade de candles insuficiente", fg="#ffcb76")
            else:
                rompidas = sum(z.rompida for z in self.zonas)
                self.situacao.configure(text=f"Zonas ativas: {len(self.zonas)-rompidas} · Rompidas: {rompidas}", fg="white")
            self.contagem.configure(text=f"Candles detectados: {len(self.leituras)}")
            if self.previa is not None:
                self.atualizar_previa()
        except Exception as erro:
            self.parar()
            messagebox.showerror("Falha no monitoramento", str(erro), parent=self.janela)
            return
        self.total += 1
        self.estado.configure(text=f"●  Em execução   ·   {self.total} capturas")
        espera = 1 / FPS - (perf_counter() - inicio)
        self.agendamento = self.janela.after(max(1, round(espera * 1000)), self.capturar)

    def parar(self):
        self.fechar_previa()
        self.sinal.pack_forget()
        self.ver.pack_forget()
        self.contagem.pack_forget()
        self.zoom.pack_forget()
        self.status_m1.pack_forget()
        self.rastreador = RastreadorM1()
        self.ativo = None
        self.abertura = AberturaM1()
        self.aviso_ate = 0
        self.situacao.pack_forget()
        if self.agendamento is not None:
            self.janela.after_cancel(self.agendamento)
            self.agendamento = None
        for faixa in self.bordas:
            faixa.destroy()
        self.bordas.clear()
        self.botao_parar.pack_forget()
        self.titulo.configure(text="Selecionar monitor")
        self.opcoes.pack(before=self.estado, padx=32, pady=22)
        self.estado.configure(text="Monitoramento parado")
        self.estado.pack_configure(pady=(0, 22))

    def fechar(self):
        self.parar()
        self.janela.destroy()


def iniciar():
    ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
    with ScreenCapture() as tela:
        janela = tk.Tk()
        Painel(janela, tela)
        janela.mainloop()
