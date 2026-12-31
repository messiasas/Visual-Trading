import ctypes
import tkinter as tk
from datetime import datetime
from tkinter import messagebox
from time import perf_counter

import cv2 as cv
import numpy as np

from capture import ScreenCapture
from analysis.pivos import identificar_pivos
from analysis.grafico import classificar_grafico
from analysis.zones import AberturaM1, centro, reconstruir_m15, zonas
from vision.chart_tracker import RastreadorM1, analisar_monitor, orientar_zoom
from vision.preco import ler_preco
from vision.escala import calibrar
from vision.relogio import Relogio, ler_hora


FUNDO = "#101824"
VERDE = "#45e2b1"
FPS = 5
CORES_GRAFICO = {"RUIM": "#ff6464", "MÉDIO": "#ffda52", "BOM": VERDE, None: "#b9c9db"}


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
        self.m15 = None
        self.qualidade = None
        self.pivos = []
        self.zoom = self.rotulo("", 10, "#b9c9db")
        self.zoom.configure(height=2, width=30)
        self.rastreador = RastreadorM1()
        self.relogio = Relogio()
        self.eixo = None
        self.ativo = None
        self.abertura = AberturaM1()
        tamanho_botao = dict(font=("Segoe UI", 12, "bold"), width=18, pady=8)
        self.ver = tk.Button(janela, text="Ver marcações", command=self.abrir_previa,
                             bg="#21354b", fg="white", relief="flat", cursor="hand2",
                             **tamanho_botao)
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
            janela, text="Parar", command=self.parar, **tamanho_botao,
            bg="#ff7979", activebackground="#ffaaaa", fg=FUNDO, relief="flat",
            cursor="hand2",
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
        self.opcoes.pack_forget()
        self.estado.pack_forget()
        self.titulo.configure(text=f"Monitor {numero}")
        self.zoom.pack(padx=24, pady=(12, 18))
        self.ver.pack(padx=46, pady=(0, 10))
        self.botao_parar.pack(padx=46, pady=(0, 24))
        marcar_monitor(self.janela, monitor, self.bordas)
        self.capturar()

    def abrir_previa(self):
        if self.previa is not None:
            self.previa.lift()
            return
        self.previa = tk.Toplevel(self.janela, bg=FUNDO)
        self.previa.title("F11 ou duplo clique: tela cheia  |  Esc: sair  |  ▼ Topo laranja  |  ▲ Fundo lilás  |  M1 em ciano  |  Corpos em amarelo  |  Resistência em vermelho  |  Suporte em verde")
        self.tela_cheia = False
        self.previa.bind("<F11>", lambda e: self.definir_tela_cheia(not self.tela_cheia))
        self.previa.bind("<Escape>", lambda e: self.definir_tela_cheia(False))
        self.previa.bind("<Double-Button-1>", lambda e: self.definir_tela_cheia(not self.tela_cheia))
        self.previa.protocol("WM_DELETE_WINDOW", self.fechar_previa)
        self.lateral = tk.Frame(self.previa, bg="#162338")
        self.lateral.pack(side="right", fill="y")
        tk.Label(self.lateral, text="Gráfico", font=("Segoe UI", 12, "bold"),
                 bg="#162338", fg="white").pack(padx=20, pady=(24, 8))
        self.nota = tk.Label(self.lateral, width=11, font=("Segoe UI", 14, "bold"), bg="#162338")
        self.nota.pack(padx=6)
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
        self.nota.configure(text=self.qualidade or "—", fg=CORES_GRAFICO[self.qualidade])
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
            disponivel = max(1, self.previa.winfo_width() - self.lateral.winfo_reqwidth())
            escala = min(disponivel / largura, self.previa.winfo_height() / altura)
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
            texto = f"{len(z.contatos)} toques"
            if z.m15:
                texto += " / M15"
            if z.invertida:
                texto += " / inversao"
            pos = (min(a, max(0, reduzida.shape[1]-195)), max(14, topo-5) if z.resistencia
                   else min(reduzida.shape[0]-4, base+15))
            for tinta, esp in [((10, 10, 10), 3), (cor, 1)]:
                cv.putText(reduzida, texto, pos, cv.FONT_HERSHEY_SIMPLEX, .4, tinta, esp, cv.LINE_AA)
        for pivo in self.pivos:
            x = round((pivo.candle.caixa[0] + pivo.candle.caixa[2] / 2) * escala)
            lado = -1 if pivo.topo else 1
            y = round(pivo.y * escala) + lado * 3
            cor = (30, 160, 255) if pivo.topo else (255, 145, 210)
            pontos = np.array([(x, y), (x-5, y+lado*8), (x+5, y+lado*8)], np.int32)
            cv.fillConvexPoly(reduzida, pontos, cor, cv.LINE_AA)
            cv.polylines(reduzida, [pontos], True, (15, 15, 15), 1, cv.LINE_AA)
        if self.ativo:
            x, y, w = self.ativo
            centro = (round(x * escala), round(y * escala))
            raio = max(7, round(w * escala / 2) + 3)
            cv.circle(reduzida, centro, raio, (255, 220, 50), 2, cv.LINE_AA)
            numero = self.abertura.id_atual.split(":")[-1]
            cv.putText(reduzida, f"M1 #{numero}", (centro[0] - 32, centro[1] - raio - 6),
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
            local = datetime.now().astimezone()
            self.area, self.leituras = analisar_monitor(frame)
            preco = ler_preco(frame, self.area)
            self.eixo = calibrar(frame, self.area, preco)
            leitura = ler_hora(frame) if self.area else None
            primeira_sincronia = self.relogio.sincronizado is None
            horario = self.relogio.atualizar(local, inicio, leitura)
            if primeira_sincronia and self.relogio.sincronizado:
                self.abertura.sincronizar_inicio(horario)
            self.ativo = self.rastreador.atualizar(frame, self.area, self.leituras)
            aviso, adequado = orientar_zoom(self.area, self.leituras)
            self.zoom.configure(text=aviso, fg=VERDE if adequado else "#ffcb76")
            fechados = self.leituras[:-1]
            if self.ativo:
                x, _, w = self.ativo
                fechados = [c for c in self.leituras if centro(c) < x - .7 * w]
            ref = (horario, self.ativo[0]) if self.ativo else None
            self.m15 = reconstruir_m15(fechados, ref, self.eixo)
            self.qualidade = classificar_grafico(fechados) if ref else None
            continuar = self.qualidade in ("MÉDIO", "BOM")
            self.zonas = zonas(fechados, referencia=ref) if continuar else []
            self.pivos = identificar_pivos(fechados) if continuar else []
            self.abertura.atualizar(self.ativo, fechados, inicio, horario, escala=self.eixo,
                                    avaliar_sinal=continuar)
            self.leituras = self.abertura.ids.atribuir(self.leituras, self.ativo, self.abertura.total)
            if self.previa is not None:
                self.atualizar_previa()
        except Exception as erro:
            self.parar()
            messagebox.showerror("Falha no monitoramento", str(erro), parent=self.janela)
            return
        espera = 1 / FPS - (perf_counter() - inicio)
        self.agendamento = self.janela.after(max(1, round(espera * 1000)), self.capturar)

    def parar(self):
        self.fechar_previa()
        self.m15 = None
        self.qualidade = None
        self.ver.pack_forget()
        self.zoom.pack_forget()
        self.rastreador = RastreadorM1()
        self.relogio = Relogio()
        self.eixo = None
        self.ativo = None
        self.abertura = AberturaM1()
        if self.agendamento is not None:
            self.janela.after_cancel(self.agendamento)
            self.agendamento = None
        for faixa in self.bordas:
            faixa.destroy()
        self.bordas.clear()
        self.botao_parar.pack_forget()
        self.titulo.configure(text="Selecionar monitor")
        self.opcoes.pack(padx=32, pady=22)
        self.estado.configure(text="Monitoramento parado")
        self.estado.pack(padx=24, pady=(0, 22))

    def fechar(self):
        self.parar()
        self.janela.destroy()


def iniciar():
    ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
    with ScreenCapture() as tela:
        janela = tk.Tk()
        Painel(janela, tela)
        janela.mainloop()
