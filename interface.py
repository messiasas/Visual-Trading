import ctypes
import os
import monitor_testes as testes
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, filedialog
import coleta
import galeria_testes
import ia_local
from analysis.entrada import estudar
from analysis.simulacao import preparar, detectar
from analysis.padroes import referencias, impulso, gap_medida
from time import perf_counter

import cv2 as cv
import numpy as np

from capture import ScreenCapture
from capture.janelas import CapturaJanela, listar_janelas
from analysis.pivos import identificar_pivos
from analysis.grafico import classificar_grafico
from analysis.linhas import acompanhar_diagonais, rompimento_recente
from analysis.regiao import MarcacoesM1, selecionar_regiao
from analysis.movimento import (analisar_estrutura, classificar_tendencia, fluxo_chegada,
                                avancos_mesmo_grafico, projetar_linha)
from analysis.zones import AberturaM1, centro, reconstruir_m15, zonas, extremos_m15
from vision.chart_tracker import RastreadorM1, analisar_monitor, orientar_zoom, sequencia_visual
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
        self.tela_base = tela
        self.principal = self
        self.paineis = {}
        self.seletor = None
        self.bordas = []
        self.agendamento = None
        self.previa = None
        self.foto = None
        self.previa_pendente = False
        self.ultimo_desenho = 0
        self.entrada_exibida = None
        self.minuto_marcado = None
        self.treino = None
        self.testes = testes.MonitorTestes()
        self.ia = ia_local.Assistente()
        self.leitura = None
        self.entrada = None
        self.medidas = None
        self.sugestoes = {}
        self.cache_ia = None
        self.config_testes = None
        self.m15 = None
        self.qualidade = None
        self.marcacoes_m1 = None
        self.transformacao_m1 = (0, 1, 0)
        self.quadro_anterior = []
        self.linha_guia = None
        self.estrutura = self.tendencia = None
        self.zonas = []
        self.regiao = None
        self.rompimento = None
        self.linhas = ()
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
        self.titulo = self.rotulo("Selecionar fonte", 19, "white")
        self.titulo.pack()
        self.opcoes = tk.Frame(janela, bg=FUNDO)
        self.opcoes.pack(padx=32, pady=22)
        self.botoes = []
        for numero, monitor in enumerate(tela.monitores, 1):
            self.criar_botao(numero, monitor)
        self.estado = self.rotulo("Selecione um monitor ou janela" if self.botoes
                                  else "Nenhum monitor encontrado", 10, "#b9c9db")
        self.estado.pack(padx=24, pady=(0, 22))
        self.botao_janela = tk.Button(janela, text="Escolher janela", command=self.escolher_janela,
                                      bg="#21354b", fg=VERDE, relief="flat", cursor="hand2",
                                      **tamanho_botao)
        self.botao_janela.pack(pady=(0, 10))
        self.botao_treino = tk.Button(janela, text="Treinamento", command=self.abrir_treino,
                                      bg="#21354b", fg="white", relief="flat", cursor="hand2",
                                      **tamanho_botao)
        self.botao_treino.pack(pady=(0, 16))
        self.botao_testes = tk.Button(janela, text="Testes", command=self.abrir_testes,
                                      bg="#21354b", fg="white", relief="flat", cursor="hand2",
                                      **tamanho_botao)
        self.botao_testes.pack(pady=(0, 16))
        self.botao_parar = tk.Button(
            janela, text="Parar", command=self.parar, **tamanho_botao,
            bg="#ff7979", activebackground="#ffaaaa", fg=FUNDO, relief="flat",
            cursor="hand2",
        )

    def atualizar_testes(self):
        monitor = self.testes
        contador = f"{monitor.total}/{testes.LIMITE}"
        self.botao_testes.configure(text=f"Testes  {contador}" if monitor.ativo or monitor.total
                                    else "Testes", fg=VERDE if monitor.ativo else "white")
        if self.config_testes is None:
            return
        estado = "Concluído" if monitor.total == testes.LIMITE else "Desativado"
        if monitor.ativo:
            estado = "Aguardando condições" if monitor.ultimo is not None else "Aguardando imagem"
            if monitor.pendente:
                estado = "Entrada escolhida • Aguardando fechamento M1"
            elif monitor.registrado:
                estado = "Registrado • Aguardando nova ocorrência"
            elif monitor.restante:
                s = monitor.restante
                estado = f"Próxima captura liberada em {s//60}:{s%60:02d}"
        self.status_testes.configure(text=f"{estado}   •   {contador} prints")

    def coluna_testes(self, painel, campo):
        coluna = tk.Frame(painel, bg="#162338")
        coluna.pack(side="left", fill="y", padx=3)
        titulo = {"Candle": "Candle-chave", "Entrada": "Entrada (opcional)"}.get(campo, campo)
        tk.Label(coluna, text=titulo, bg="#162338", fg=VERDE, width=19,
                 font=("Segoe UI", 10, "bold")).pack(pady=5)
        grupo = {}
        for valor in testes.OPCOES[campo]:
            var = tk.BooleanVar(coluna, value=valor in self.testes.filtros.get(campo, ()))
            grupo[valor] = var
            tk.Checkbutton(coluna, text=valor, variable=var, fg="white", bg="#162338",
                           activeforeground="white", activebackground="#21354b",
                           selectcolor="#21354b", font=("Segoe UI", 10),
                           cursor="hand2").pack(anchor="w", padx=6)
        return grupo

    def abrir_testes(self):
        if self.config_testes is not None:
            self.config_testes.lift()
            return
        caixa = self.config_testes = tk.Toplevel(self.janela, bg=FUNDO)
        caixa.title("Visual Trading • Testes")
        caixa.resizable(False, False)
        caixa.update_idletasks()
        win = ctypes.windll.user32
        win.SetWindowDisplayAffinity(win.GetParent(caixa.winfo_id()), 0x11)
        def fechar():
            self.config_testes = None
            caixa.destroy()
        caixa.protocol("WM_DELETE_WINDOW", fechar)
        tk.Label(caixa, text="Testes de captura", font=("Segoe UI", 16, "bold"),
                 bg=FUNDO, fg="white").pack(pady=(18, 5))
        tk.Label(caixa, bg=FUNDO, fg="#b9c9db", font=("Segoe UI", 10),
                 text="O print é salvo quando todas as colunas marcadas coincidem. Em cada coluna, basta uma opção.\n"
                      "Entradas são salvas após o fechamento M1. Escolha a modalidade em Região e fluxo.").pack()
        from tkinter import ttk
        abas = ttk.Notebook(caixa)
        abas.pack(padx=14, pady=10, fill="both", expand=True)
        escolhas = {}
        paginas = {
            "Seleção do print": ("Gráfico", "Tendência", "Região", "Candle", "Entrada"),
            "Detalhes do candle": ("Cor", "Qualidade", "Preenchimento", "Espaço", "Gap de medida"),
            "Região e fluxo": ("Força da região", "Confluência", "Fluxo", "Movimento", "Modalidade"),
        }
        for nome, grupos in paginas.items():
            painel = tk.Frame(abas, bg=FUNDO)
            abas.add(painel, text=nome)
            for campo in grupos:
                escolhas[campo] = self.coluna_testes(painel, campo)
        def selecionados():
            return {k: {v for v, var in grupo.items() if var.get()}
                    for k, grupo in escolhas.items()}

        def marcar(valor, todas_as_abas=False):
            grupos = escolhas if todas_as_abas else paginas[abas.tab("current", "text")]
            for campo in grupos:
                for var in escolhas[campo].values():
                    var.set(valor)

        atalhos = tk.Frame(caixa, bg=FUNDO)
        atalhos.pack(pady=(0,8))
        for nome, acao in (("Selecionar todos", lambda: marcar(True)),
                           ("Limpar aba", lambda: marcar(False)),
                           ("Limpar filtros", lambda: marcar(False, todas_as_abas=True))):
            tk.Button(atalhos, text=nome, command=acao, bg="#21354b", fg="white",
                      relief="flat", padx=10).pack(side="left", padx=4)
        tempo = tk.Frame(caixa, bg=FUNDO)
        tempo.pack()
        tk.Label(tempo, text="Intervalo entre prints", fg=VERDE, bg=FUNDO,
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=6)
        campos = []
        for unidade, valor in zip(("min", "s"), divmod(self.testes.intervalo, 60)):
            entrada = tk.Entry(tempo, width=5, justify="center", font=("Segoe UI", 11))
            entrada.insert(0, str(valor))
            entrada.pack(side="left")
            campos.append(entrada)
            tk.Label(tempo, text=unidade, bg=FUNDO, fg="white").pack(side="left", padx=5)
        tk.Label(caixa, bg=FUNDO, fg="#b9c9db", font=("Segoe UI", 10),
                 text="O primeiro print é imediato. Depois, o app aguarda o intervalo\n"
                      "e verifica os filtros novamente. Zero salva uma vez por ocorrência.\n"
                      "Até 30 prints por sessão."
                 ).pack(pady=10)
        self.status_testes = tk.Label(caixa, fg="white", bg=FUNDO, font=("Segoe UI", 11))
        self.status_testes.pack()
        def aplicar():
            filtros = selecionados()
            if not any(filtros.values()):
                messagebox.showinfo("Testes", "Marque pelo menos uma opção.", parent=caixa)
                return
            try:
                minutos, segundos = (int(c.get().strip() or "0") for c in campos)
                if minutos < 0 or not 0 <= segundos < 60:
                    raise ValueError
            except ValueError:
                messagebox.showinfo("Intervalo entre prints", "Use minutos inteiros a partir de zero e segundos de 0 a 59.",
                                    parent=caixa)
                return
            self.testes.iniciar(filtros, minutos*60 + segundos)
            self.atualizar_testes()
            fechar()
        def desativar():
            self.testes.ativo = False
            self.testes.interromper()
            self.atualizar_testes()
        def abrir_pasta():
            try:
                testes.PASTA.mkdir(parents=True, exist_ok=True)
                os.startfile(testes.PASTA)
            except OSError as erro:
                messagebox.showerror("Prints", str(erro), parent=caixa)
        barra = tk.Frame(caixa, bg=FUNDO)
        barra.pack(pady=16)
        for nome, acao in (("Abrir prints", abrir_pasta), ("Desativar", desativar),
                           ("Iniciar nova sessão", aplicar)):
            tk.Button(barra, text=nome, command=acao, relief="flat", cursor="hand2",
                      bg="#21354b", fg=VERDE if acao == aplicar else "white",
                      font=("Segoe UI", 10, "bold"), padx=10, pady=6).pack(side="left", padx=4)
        self.atualizar_testes()

    def escolher_motivos(self, atuais, grupos=None, pai=None):
        pai = pai or self.treino
        caixa = tk.Toplevel(pai, bg=FUNDO)
        caixa.title("Motivos da classificação")
        caixa.transient(pai)
        caixa.resizable(False, False)
        tk.Label(caixa, text="Marque quantos motivos quiser", bg=FUNDO, fg="white",
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=18, pady=14)
        painel = tk.Frame(caixa, bg=FUNDO)
        painel.pack(padx=10)
        opcoes = {}
        for titulo, grupo in (grupos or coleta.MOTIVOS).items():
            coluna = tk.Frame(painel, bg="#162338")
            coluna.pack(side="left", padx=4, fill="y")
            tk.Label(coluna, text=titulo, font=("Segoe UI", 10, "bold"), fg=VERDE,
                     bg="#162338").pack(anchor="w", padx=9, pady=8)
            for codigo, texto in grupo.items():
                opcoes[codigo] = tk.BooleanVar(caixa, value=codigo in atuais)
                tk.Checkbutton(coluna, text=texto, variable=opcoes[codigo], fg="white",
                               bg="#162338", selectcolor="#21354b", activebackground="#21354b",
                               activeforeground="white", font=("Segoe UI", 10), cursor="hand2"
                               ).pack(anchor="w", padx=6, pady=3)
        resposta = None

        def aplicar():
            nonlocal resposta
            resposta = [codigo for codigo, valor in opcoes.items() if valor.get()]
            caixa.destroy()

        for texto, comando in (("Aplicar", aplicar), ("Cancelar", caixa.destroy)):
            tk.Button(caixa, text=texto, command=comando, bg="#21354b", fg="white",
                      font=("Segoe UI", 10, "bold"), width=12, relief="flat", pady=6
                      ).pack(side="right", padx=12, pady=14)
        caixa.bind("<Escape>", lambda _: caixa.destroy())
        caixa.grab_set()
        caixa.wait_window()
        return resposta

    def abrir_treino(self):
        if self.treino and self.treino.winfo_exists():
            self.treino.lift()
            return
        janela = self.treino = tk.Toplevel(self.janela, bg=FUNDO)
        janela.title("Visual Trading · Treinamento")
        largura = min(1120, round(janela.winfo_screenwidth() * .88))
        altura = min(740, round(janela.winfo_screenheight() * .82))
        janela.geometry(f"{largura}x{altura}")
        barra = tk.Frame(janela, bg=FUNDO)
        barra.pack(fill="x", padx=18, pady=14)
        rodape = tk.Frame(janela, bg=FUNDO)
        rodape.pack(side="bottom", pady=(0, 16))
        aviso = tk.Label(rodape, bg=FUNDO, fg="#b9c9db", font=("Segoe UI", 10))
        aviso.pack(pady=10)
        imagem = tk.Label(janela, bg="#0c1420", fg="white", font=("Segoe UI", 14),
                          text="Capture o gráfico monitorado ou importe um print.")
        imagem.pack(fill="both", expand=True, padx=18)
        total = tk.Label(barra, bg=FUNDO, fg=VERDE, font=("Segoe UI", 11, "bold"))
        total.pack(side="right")
        botoes = []
        amostra = None
        motivos = []

        def selecionar():
            escolha = self.escolher_motivos(motivos)
            if escolha is not None:
                motivos[:] = escolha
                motivo.configure(text=f"Motivos ({len(motivos)})")
        arquivos = ()
        posicao = salvos = pulados = repetidos = falhas = 0

        contagem = coleta.contagem()

        def atualizar_total():
            total.configure(text="   ·   ".join(
                f"{c.replace('MEDIO', 'MÉDIO')} {n}" for c, n in contagem.items()))

        def exibir(texto):
            aviso.configure(text=texto)
            if amostra is None:
                motivos.clear()
            motivo.configure(text=f"Motivos ({len(motivos)})", state="normal" if amostra else "disabled")
            pular.configure(state="normal" if arquivos and amostra else "disabled")
            for botao in botoes:
                botao.configure(state="normal" if amostra else "disabled")

        def miniatura(quadro):
            h, w = quadro.shape[:2]
            fator = min(1, (largura-44)/w, (altura-195)/h)
            mini = cv.resize(quadro, None, fx=fator, fy=fator, interpolation=cv.INTER_AREA)
            return tk.PhotoImage(data=cv.imencode(".ppm", mini)[1].tobytes(), format="PPM")

        def apresentar(nova, prefixo=""):
            nonlocal amostra
            quadro, dados = nova
            imagem.foto = miniatura(quadro)
            imagem.configure(image=imagem.foto, text="")
            motivos.clear()
            amostra = nova
            detalhe = "M1 confirmado" if dados["m1_confirmado"] else "Última detecção excluída por precaução"
            exibir(f"{prefixo}{len(dados['candles_px'])} candles  ·  {detalhe}")

        def carregar():
            try:
                if self.agendamento is None:
                    raise ValueError("Selecione um monitor ou janela para capturar.")
                if isinstance(self.tela, CapturaJanela) and self.tela.sem_imagem():
                    raise ValueError("Aguarde a imagem da plataforma. Mantenha a janela restaurada.")
                apresentar(coleta.preparar(self.tela.ultimo_frame, self.leituras, self.ativo,
                                           self.eixo, instante=self.instante_frame))
            except (OSError, ValueError, cv.error) as erro:
                messagebox.showwarning("Captura indisponível", str(erro), parent=janela)

        def finalizar():
            nonlocal arquivos, amostra
            arquivos = ()
            amostra = None
            capturar.configure(state="normal")
            importar.configure(text="Importar prints", command=iniciar_lote)
            pular.pack_forget()
            imagem.configure(image="", text="Lote encerrado")
            exibir(f"{salvos} salvos  ·  {pulados} pulados  ·  {repetidos} repetidos  ·  {falhas} inválidos")

        def avancar():
            nonlocal posicao, repetidos, falhas, amostra
            if not arquivos:
                return
            amostra = None
            if posicao == len(arquivos):
                finalizar()
                return
            nome = arquivos[posicao]
            posicao += 1
            prefixo = f"Print {posicao} de {len(arquivos)}  ·  "
            imagem.configure(image="", text="Carregando…")
            exibir(prefixo + "Carregando…")
            try:
                nova = coleta.importar(nome)
                chave, _ = coleta.codificar(nova[0])
                if not (coleta.BASE / chave).exists():
                    apresentar(nova, prefixo)
                    return
                repetidos += 1
                motivo = "Recorte já salvo"
            except (OSError, ValueError, cv.error) as erro:
                falhas += 1
                motivo = str(erro)
            if len(arquivos) == 1:
                messagebox.showwarning("Print indisponível", motivo, parent=janela)
            janela.after(1, avancar)

        def iniciar_lote():
            nonlocal arquivos, posicao, salvos, pulados, repetidos, falhas
            nomes = filedialog.askopenfilenames(parent=janela, title="Selecione um ou mais prints",
                filetypes=[("Prints", "*.png *.jpg *.jpeg *.bmp")])
            if not nomes:
                return
            arquivos = nomes
            posicao = salvos = pulados = repetidos = falhas = 0
            capturar.configure(state="disabled")
            importar.configure(text="Encerrar lote", command=finalizar)
            pular.pack(side="left", padx=6)
            avancar()

        def pular_atual():
            nonlocal pulados
            pulados += 1
            avancar()

        def gravar(classe):
            nonlocal amostra, salvos
            if amostra is None:
                return
            try:
                coleta.salvar(amostra, classe, motivos=motivos)
            except (OSError, ValueError, cv.error) as erro:
                messagebox.showwarning("Exemplo não salvo", str(erro), parent=janela)
                return
            amostra = None
            contagem[classe] += 1
            atualizar_total()
            if arquivos:
                salvos += 1
                avancar()
                return
            exibir("Salvo como " + classe.replace("MEDIO", "MÉDIO") + "  ·  Capture ou importe outro gráfico")

        estilo = dict(font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2", pady=7)
        def revisar():
            galeria = tk.Frame(janela, bg=FUNDO)
            galeria.place(relwidth=1, relheight=1)
            topo = tk.Frame(galeria, bg=FUNDO)
            topo.pack(fill="x", padx=16, pady=12)
            acoes = tk.Frame(galeria, bg=FUNDO)
            acoes.pack(side="bottom", pady=14)
            status = tk.Label(galeria, bg=FUNDO, font=("Segoe UI", 11, "bold"))
            status.pack(side="bottom", pady=(8, 0))
            foto = tk.Label(galeria, bg="#0c1420", fg="white", font=("Segoe UI", 13))
            foto.pack(fill="both", expand=True, padx=16)
            itens = coleta.listar()
            indice = 0
            filtro = tk.StringVar(value="Todos")
            notas = {}

            def mostrar(posicao):
                nonlocal indice
                indice = max(0, min(posicao, len(itens)-1))
                anterior.configure(state="normal" if indice else "disabled")
                proximo.configure(state="normal" if indice+1 < len(itens) else "disabled")
                for b in notas.values():
                    b.configure(state="disabled")
                excluir.configure(state="disabled")
                editar.configure(state="disabled", text="Motivos")
                foto.configure(image="", text="")
                if not itens:
                    status.configure(text="Nenhum gráfico nesta categoria", fg="white")
                    return
                _, chave, classe = itens[indice]
                nome = classe.replace("MEDIO", "MÉDIO")
                status.configure(text=f"{indice+1} de {len(itens)}    ·    {nome}    ·    Clique em outra nota para corrigir",
                                 fg=CORES_GRAFICO[nome])
                try:
                    quantidade = len(coleta.ler_motivos(chave))
                    png = (coleta.BASE / chave / "grafico.png").read_bytes()
                    quadro = cv.imdecode(np.frombuffer(png, np.uint8), cv.IMREAD_COLOR)
                    if quadro is None:
                        raise ValueError("PNG inválido")
                    foto.preview = miniatura(quadro)
                    foto.configure(image=foto.preview)
                except (tk.TclError, OSError, cv.error, ValueError):
                    foto.configure(text="Não foi possível abrir a imagem.")
                    return
                for c, b in notas.items():
                    b.configure(state="disabled" if c == classe else "normal")
                excluir.configure(state="normal")
                editar.configure(state="normal", text=f"Motivos ({quantidade})")

            def editar_motivos():
                chave = itens[indice][1]
                try:
                    escolha = self.escolher_motivos(coleta.ler_motivos(chave))
                    if escolha is not None:
                        coleta.reclassificar(chave, motivos=escolha)
                        editar.configure(text=f"Motivos ({len(escolha)})")
                except (OSError, ValueError) as erro:
                    messagebox.showwarning("Erro nos motivos", str(erro), parent=janela)

            def filtrar(*_):
                nonlocal itens
                categoria = filtro.get().replace("MÉDIO", "MEDIO")
                itens = [item for item in coleta.listar() if categoria in ("Todos", item[2])]
                mostrar(0)

            def alterar(classe=None):
                _, chave, _ = itens[indice]
                if not classe and not messagebox.askyesno("Excluir gráfico",
                        "Mover este gráfico e seus dados para a lixeira local?", parent=janela,
                        default="no"):
                    return
                try:
                    if classe:
                        coleta.reclassificar(chave, classe)
                    else:
                        coleta.excluir(chave)
                except (OSError, ValueError) as erro:
                    messagebox.showwarning("Alteração não salva", str(erro), parent=janela)
                    return
                if classe and filtro.get() == "Todos":
                    itens[indice] = (itens[indice][0], chave, classe)
                else:
                    itens.pop(indice)
                contagem.update(coleta.contagem())
                atualizar_total()
                mostrar(indice)
                if imagem.cget("image") and amostra is None:
                    imagem.configure(image="", text="Capture ou importe outro gráfico.")
                    exibir("Base atualizada.")

            def controle(texto, comando):
                b = tk.Button(topo, text=texto, command=comando, bg="#21354b", fg="white",
                              padx=12, **estilo)
                b.pack(side="left", padx=4)
                return b

            controle("Voltar", galeria.destroy)
            menu = tk.OptionMenu(topo, filtro, "Todos", "BOM", "MÉDIO", "RUIM", command=filtrar)
            menu.configure(bg="#21354b", fg="white", width=9, highlightthickness=0,
                           font=("Segoe UI", 11, "bold"), relief="flat")
            menu.pack(side="left", padx=12)
            anterior = controle("Anterior", lambda: mostrar(indice-1))
            proximo = controle("Próximo", lambda: mostrar(indice+1))
            editar = controle("Motivos", editar_motivos)
            excluir = tk.Button(topo, text="Excluir", command=alterar, fg="#ff7979",
                                bg="#21354b", padx=12, **estilo)
            excluir.pack(side="right")
            for c in coleta.CLASSES:
                nome = c.replace("MEDIO", "MÉDIO")
                notas[c] = tk.Button(acoes, text=nome, width=13, bg=CORES_GRAFICO[nome],
                                     fg=FUNDO, disabledforeground=FUNDO,
                                     command=lambda nota=c: alterar(nota), **estilo)
                notas[c].pack(side="left", padx=6)
            mostrar(0)

        def treinar():
            resumo = self.principal.ia.treinar()
            messagebox.showinfo("IA local", resumo + "\n\nSugestões para comparação na prévia. "
                                "Cada categoria precisa de 20 exemplos e duas classes com pelo menos 3 cada.",
                                parent=janela)
        tk.Button(barra, text="Treinar IA", command=treinar, bg="#21354b", fg=VERDE,
                  padx=8, **estilo).pack(side="left", padx=(0, 8))
        tk.Button(barra, text="Prints de testes", command=lambda: galeria_testes.Galeria(self),
                  bg="#21354b", fg="white", padx=10, **estilo).pack(side="left", padx=(0, 8))
        tk.Button(barra, text="Meus gráficos", command=revisar, bg="#21354b", fg="white",
                  padx=14, **estilo).pack(side="left", padx=(0, 10))
        capturar = tk.Button(barra, text="Capturar gráfico", command=carregar, fg="white",
                             bg="#21354b", padx=14, **estilo)
        importar = tk.Button(barra, text="Importar prints", command=iniciar_lote, fg="white",
                             bg="#21354b", padx=14, **estilo)
        for controle in (capturar, importar):
            controle.pack(side="left", padx=(0, 10))
        pular = tk.Button(rodape, text="Pular", command=pular_atual, fg="white", bg="#21354b",
                          padx=14, **estilo)
        motivo = tk.Button(rodape, text="Motivos", command=selecionar, fg="white", bg="#21354b",
                           padx=12, **estilo)
        motivo.pack(side="left", padx=6)
        for classe in coleta.CLASSES:
            nome = classe.replace("MEDIO", "MÉDIO")
            botao = tk.Button(rodape, text=nome, width=13, bg=CORES_GRAFICO[nome], fg=FUNDO,
                              command=lambda c=classe: gravar(c), **estilo)
            botao.pack(side="left", padx=6)
            botoes.append(botao)
        atualizar_total()
        exibir("Confira o recorte antes de salvar. Uma nova captura substitui a prévia.")
        janela.update_idletasks()
        win = ctypes.windll.user32
        win.SetWindowDisplayAffinity(win.GetParent(janela.winfo_id()), 0x11)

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

    def escolher_janela(self):
        if self.principal is not self:
            return self.principal.escolher_janela()
        if self.seletor is not None:
            self.seletor.deiconify()
            self.seletor.lift()
            return
        caixa = self.seletor = tk.Toplevel(self.janela, bg=FUNDO)
        caixa.title("Janelas da IQ Option")
        caixa.resizable(False, False)

        def fechar():
            self.seletor = None
            caixa.destroy()

        def acao(origem, mostrar=False):
            try:
                if mostrar:
                    origem.mostrar()
                    atualizar()
                    return
                if origem.hwnd not in self.paineis and origem.minimizada():
                    origem.mostrar()
                self.abrir_plataforma(origem)
                fechar()
            except Exception as erro:
                messagebox.showerror("Janela indisponível", str(erro), parent=caixa)

        def atualizar():
            for widget in lista.winfo_children():
                widget.destroy()
            janelas = listar_janelas()
            if not janelas:
                tk.Label(lista, text="Abra a IQ Option e clique em Atualizar.",
                         bg=FUNDO, fg="white").pack(pady=12)
            for origem in janelas:
                linha = tk.Frame(lista, bg="#162338")
                linha.pack(fill="x", pady=3)
                ativa = origem.hwnd in self.paineis
                estado = "Minimizada" if origem.minimizada() else "Aberta"
                tk.Label(linha, text=f"{origem.nome}   ·   {estado}", width=32, anchor="w",
                         font=("Segoe UI", 10), bg="#162338", fg="white").pack(side="left", padx=10)
                for nome, mostrar in (("Localizar", True), ("Ver painel" if ativa else "Analisar", False)):
                    tk.Button(linha, text=nome, command=lambda j=origem,m=mostrar: acao(j,m),
                              bg="#21354b", fg="white" if mostrar else VERDE, relief="flat",
                              width=11, cursor="hand2").pack(side="left", padx=5, pady=9)

        caixa.protocol("WM_DELETE_WINDOW", fechar)
        tk.Label(caixa, text="Escolha a janela da IQ Option", bg=FUNDO, fg="white",
                 font=("Segoe UI", 14, "bold")).pack(pady=(16, 6))
        tk.Label(caixa, text="Localizar traz a plataforma para a frente. Analisar restaura a janela.\n"
                 "Ela pode ficar atrás de outra janela, mas não minimizada.",
                 bg=FUNDO, fg="#b9c9db", font=("Segoe UI", 10)).pack()
        lista = tk.Frame(caixa, bg=FUNDO)
        lista.pack(padx=16, pady=12)
        tk.Button(caixa, text="Atualizar", command=atualizar, bg="#21354b", fg="white",
                  relief="flat", width=14, cursor="hand2").pack(pady=(0,16))
        atualizar()

    def abrir_plataforma(self, origem):
        if self.principal is not self:
            return self.principal.abrir_plataforma(origem)
        if origem.hwnd in self.paineis:
            janela = self.paineis[origem.hwnd].janela
            janela.deiconify()
            janela.lift()
            return
        captura = CapturaJanela(origem)
        painel = self
        if self.agendamento is not None:
            painel = Painel(tk.Toplevel(self.janela), captura)
            painel.principal = self
            painel.tela_base = self.tela_base
            painel.botao_parar.configure(command=painel.fechar)
        painel.tela = captura
        self.paineis[origem.hwnd] = painel
        painel.iniciar(None, origem)
        if origem.hwnd in self.paineis:
            painel.janela.update_idletasks()
            painel.janela.lift()

    def iniciar(self, numero, monitor):
        if not self.principal.ia.versao:
            self.principal.ia.treinar()
        self.monitor = monitor
        plataforma = isinstance(self.tela, CapturaJanela)
        self.botao_janela.pack_forget()
        self.opcoes.pack_forget()
        self.estado.pack_forget()
        self.titulo.configure(text=monitor.nome if plataforma else f"Monitor {numero}")
        if plataforma:
            self.janela.title(f"Visual Trading • {monitor.nome}")
        self.botao_testes.pack_forget()
        self.botao_treino.pack_forget()
        self.zoom.pack(padx=24, pady=(12, 18))
        self.ver.pack(padx=46, pady=(0, 10))
        if plataforma:
            self.botao_janela.configure(text="Outra janela")
            self.botao_janela.pack(padx=46, pady=(0, 10))
        self.botao_treino.pack(padx=46, pady=(0, 10))
        self.botao_testes.pack(padx=46, pady=(0, 10))
        self.botao_parar.pack(padx=46, pady=(0, 24))
        if not plataforma:
            marcar_monitor(self.janela, monitor, self.bordas)
        self.capturar()

    def abrir_previa(self):
        if self.previa is not None:
            self.previa.deiconify()
            self.previa.lift()
            return
        if isinstance(self.tela, CapturaJanela) and self.tela.sem_imagem():
            # Outra análise pode ter ocupado o tempo desde o último quadro.
            self.previa_pendente = True
            return
        self._mostrar_previa()

    def _mostrar_previa(self):
        self.previa_pendente = False
        self.previa = tk.Toplevel(self.janela, bg=FUNDO)
        self.previa.title("F11 ou duplo clique: tela cheia  |  Esc: sair  |  ▼ Topo laranja  |  ▲ Fundo lilás  |  M1 em ciano  |  Corpos em amarelo  |  Resistência em vermelho  |  Suporte em verde")
        if isinstance(self.tela, CapturaJanela):
            self.previa.title(f"{self.monitor.nome}   |   {self.previa.title()}")
        self.tela_cheia = False
        self.previa.bind("<F11>", lambda e: self.definir_tela_cheia(not self.tela_cheia))
        self.previa.bind("<Escape>", lambda e: self.definir_tela_cheia(False))
        self.previa.bind("<Double-Button-1>", lambda e: self.definir_tela_cheia(not self.tela_cheia))
        self.previa.protocol("WM_DELETE_WINDOW", self.fechar_previa)
        self.lateral = tk.Frame(self.previa, bg=FUNDO)
        self.lateral.pack(side="right", fill="y")
        tela = tk.Canvas(self.lateral, bg=FUNDO, width=268, height=550,
                         highlightthickness=0, yscrollincrement=18)
        barra = tk.Scrollbar(self.lateral, command=tela.yview, width=11)
        tela.configure(yscrollcommand=barra.set)
        tela.pack(side="left", fill="y")
        lista = tk.Frame(tela, bg=FUNDO)
        tela.create_window(10, 8, anchor="nw", window=lista, width=248)
        lista.columnconfigure(0, weight=1)

        def ajustar(evento):
            altura = lista.winfo_reqheight() + 16
            tela.configure(scrollregion=(0, 0, 268, altura))
            if altura > tela.winfo_height():
                barra.pack(side="right", fill="y")
            else:
                barra.pack_forget()
                tela.yview_moveto(0)

        lista.bind("<Configure>", ajustar)
        tela.bind("<Configure>", ajustar)
        def rolar(evento):
            if str(evento.widget).startswith(str(self.lateral)) and barra.winfo_manager():
                tela.yview_scroll(-3 if evento.delta > 0 else 3, "units")
        self.previa.bind("<MouseWheel>", rolar)
        self.quadros = {}

        def campo(nome):
            indice = len(self.quadros)
            bloco = tk.Frame(lista, bg="#19283d", padx=12, pady=8,
                             highlightbackground="#30455e", highlightthickness=1)
            bloco.grid(row=indice, column=0, sticky="ew", pady=4)
            self.quadros[nome] = bloco
            titulo = f"0{indice+1}    {nome}" if nome != "IA local" else nome
            tk.Label(bloco, text=titulo, bg=bloco["bg"], fg="#abc2dc",
                     font=("Segoe UI", 10, "bold")).pack(anchor="w")
            valor = tk.Label(bloco, bg=bloco["bg"], fg="#e5edf6", wraplength=220,
                             justify="left", font=("Segoe UI", 13, "bold"))
            valor.pack(anchor="w", pady=(2, 0))
            return valor

        def detalhe(campo, cor="#c6d4e6", negrito=False):
            return tk.Label(campo.master, bg=campo["bg"], fg=cor, wraplength=220,
                            justify="left", font=("Segoe UI", 10, "bold" if negrito else "normal"))

        self.nota = campo("Gráfico")
        self.nota_tendencia = campo("Tendência")
        self.detalhes = detalhe(self.nota_tendencia)
        self.nota_regiao = campo("Região")
        self.contexto_regiao = detalhe(self.nota_regiao)
        self.fluxo_regiao = detalhe(self.nota_regiao)
        self.aviso_regiao = detalhe(self.nota_regiao, "#ffda52", True)
        self.candle_sinal = campo("Candle fechado")
        self.contexto_candle = detalhe(self.candle_sinal)
        self.nota_entrada = campo("Entrada")
        simulacao = detalhe(self.nota_entrada)
        simulacao.configure(text="Simulação M1")
        simulacao.pack(anchor="w")
        self.nota_ia = campo("IA local")
        self.nota_ia.configure(font=("Segoe UI", 10))
        self.imagem = tk.Label(self.previa, bg=FUNDO, bd=0)
        self.imagem.pack(expand=True)
        self.previa.update_idletasks()
        win = ctypes.windll.user32
        win.SetWindowDisplayAffinity(win.GetParent(self.previa.winfo_id()), 0x11)
        self.atualizar_previa()
        self.previa.update_idletasks()
        self.previa.lift()

    def definir_tela_cheia(self, ativar):
        if self.tela_cheia == ativar:
            return
        self.tela_cheia = ativar
        self.previa.attributes("-fullscreen", ativar)
        self.previa.update_idletasks()
        self.atualizar_previa()

    def fluxo_atual(self):
        if not self.regiao or not self.estrutura:
            return None
        _, escala, dy = self.transformacao_m1
        nivel = (self.regiao.y - dy) / escala
        tipo = self.regiao.tipo
        if tipo in ("LTA", "LTB", "RRC"):
            tipo = "SUPORTE" if tipo == "LTA" or self.regiao.piso_rrc else "RESISTÊNCIA"
        return fluxo_chegada(self.quadro_anterior, tipo, nivel, self.estrutura.forca)

    def texto_aviso_regiao(self, fluxo=None):
        if not self.regiao:
            return ""
        tipo = self.regiao.tipo
        if tipo in ("LTA", "LTB"):
            return ""
        if fluxo is None:
            fluxo = self.fluxo_atual()
        if fluxo in ("Fluxo aumentando", "Muito fluxo", "Forte") or (
                fluxo == "Ganhando força" and self.estrutura.forca == "Forte"):
            return "Região enfraquecida"
        if (self.tendencia, tipo) in (("BAIXA", "SUPORTE"), ("ALTA", "RESISTÊNCIA")):
            return "Cautela"
        return ""

    def regiao_disponivel(self):
        return (self.qualidade in ("MÉDIO", "BOM")
                and self.tendencia in ("ALTA", "BAIXA", "LATERAL")
                and self.regiao is not None)

    def candle_disponivel(self):
        return bool(self.regiao_disponivel() and self.ativo and self.quadro_anterior
                    and self.leitura is not None)

    def entrada_disponivel(self):
        return self.candle_disponivel() and self.leitura.padrao.nome != "Sem padrão"

    def dados_painel(self):
        dados = dict.fromkeys(testes.OPCOES)
        dados["Gráfico"] = self.qualidade
        if self.qualidade not in ("MÉDIO", "BOM"):
            return dados
        dados["Tendência"] = self.tendencia
        marca = self.marcacoes_m1.marca if self.ativo and self.marcacoes_m1 else None
        if marca:
            dados.update({"Região": marca.regiao, "Fluxo": marca.fluxo,
                          "Entrada": marca.direcao, "Modalidade": marca.modalidade,
                          "Segundo M1": round(marca.segundo, 2)})
            return dados
        if not self.regiao_disponivel():
            return dados
        r = self.regiao
        dados.update({"Região": r.tipo, "Força da região": r.forca,
                      "Confluência": "Sim" if r.confluencias else "Não",
                      "Fluxo": self.fluxo_atual()})
        if not self.candle_disponivel():
            return dados
        leitura = self.leitura
        b = self.quadro_anterior
        _, escala, dy = self.transformacao_m1
        dados.update({"Movimento": impulso(b, (r.y-dy)/escala), "Gap de medida": gap_medida(b),
                      "Candle": leitura.padrao.nome, "Cor": "Verde" if b[-1].alta else "Vermelho"})
        if self.entrada_disponivel():
            dados["Entrada"] = self.entrada or "AGUARDAR"
            if leitura.regiao:
                dados.update({"Região do candle": leitura.regiao.tipo, "Qualidade": leitura.qualidade,
                              "Preenchimento": leitura.preenchimento, "Espaço": leitura.espaco})
        return dados

    def atualizar_previa(self):
        valores = self.dados_painel()
        def mostrar(nome, ativo):
            bloco = self.quadros[nome]
            if ativo and not bloco.winfo_manager():
                bloco.grid()
            elif not ativo and bloco.winfo_manager():
                bloco.grid_remove()

        def detalhe(widget, texto):
            widget.configure(text=texto)
            if texto:
                widget.pack(anchor="w", pady=(3, 0))
            else:
                widget.pack_forget()

        passou = self.qualidade in ("MÉDIO", "BOM")
        mostrar("Tendência", passou)
        mostrar("Região", valores["Tendência"] in ("ALTA", "BAIXA", "LATERAL"))
        mostrar("Candle fechado", valores["Candle"])
        mostrar("Entrada", valores["Entrada"])
        self.nota.configure(text=self.qualidade or "—", fg=CORES_GRAFICO[self.qualidade])
        cores = {"ALTA": VERDE, "BAIXA": VERDE, "LATERAL": "#ffda52",
                 "TRANSIÇÃO": "#ffad69", "INDEFINIDA": "#c7b8ff"}
        texto = valores["Tendência"] or ("SEM DADOS" if passou else "—")
        self.nota_tendencia.configure(text=texto, fg=cores.get(texto, "#b9c9db"))
        detalhes = []
        if texto != "SEM DADOS" and passou and self.estrutura:
            detalhes.append(f"Força · {self.estrutura.forca}")
            canal = self.estrutura.canal
            if canal:
                nome = {"ALTA": "Canal de alta", "BAIXA": "Canal de baixa",
                        "LATERAL": "Canal lateral", "COMPRESSÃO": "Canal estreitando"}
                detalhes.append(nome[canal.tipo] if texto == canal.tipo else "Canal detectado")
                if canal.estreitando and canal.tipo != "COMPRESSÃO":
                    detalhes.append("Estreitando")
                detalhes.append(f"Posição {canal.posicao:.0%}")
        detalhe(self.detalhes, "\n".join(detalhes))
        r = self.regiao if valores["Região"] and not valores.get("Modalidade") else None
        self.nota_regiao.configure(text=valores["Região"] or "—", fg="#75d9ff" if valores["Região"] else "#94a5bc")
        detalhe(self.contexto_regiao, " · ".join([r.forca, *r.confluencias]) if r else "")
        fluxo = valores["Fluxo"]
        cor = {"Exaustão": VERDE, "Pouco fluxo": VERDE, "Ganhando força": "#ffda52"}
        self.fluxo_regiao.configure(fg=cor.get(fluxo, "#ff7979"))
        mostrar_forte = r and r.tipo in ("LTA", "LTB")
        detalhe(self.fluxo_regiao, fluxo if fluxo and (fluxo != "Forte" or mostrar_forte) else "")
        detalhe(self.aviso_regiao, self.texto_aviso_regiao(fluxo) if r else "")
        self.candle_sinal.configure(text=valores["Candle"] or "",
                                    fg=VERDE if valores["Cor"] == "Verde" else "#ff7979")
        linhas = []
        if valores["Movimento"]:
            linhas.append(valores["Movimento"])
        if valores["Gap de medida"]:
            linhas.append("Gap de medida · " + valores["Gap de medida"])
        if valores.get("Região do candle"):
            linhas.extend([f"{valores['Região do candle']} · {valores['Preenchimento']}",
                           f"{valores['Qualidade']} · {valores['Espaço']}"])
        detalhe(self.contexto_candle, "\n".join(linhas))
        cor = {"COMPRA": VERDE, "VENDA": "#ff7979"}.get(valores["Entrada"], "#b9c9db")
        texto_entrada = valores["Entrada"] or ""
        if valores.get("Modalidade"):
            texto_entrada += f"\n{valores['Modalidade']} · {valores['Segundo M1']:.1f}s"
        self.nota_entrada.configure(text=texto_entrada, fg=cor)
        self.entrada_exibida = self.entrada
        sugestoes = [f"{k} · {v}" for k, v in self.sugestoes.items() if valores.get(k)]
        self.nota_ia.configure(text="\n".join(sugestoes))
        mostrar("IA local", sugestoes)
        reduzida = self.quadro_marcado()
        dados = cv.imencode(".ppm", reduzida)[1].tobytes()
        if self.foto is None:
            self.foto = tk.PhotoImage(data=dados, format="PPM")
            self.imagem.configure(image=self.foto)
        else:
            self.foto.configure(data=dados, format="PPM")

    def quadro_marcado(self, original=False):
        canal = (self.estrutura.canal if self.estrutura and self.qualidade in ("MÉDIO", "BOM")
                 and self.tendencia not in (None, "SEM DADOS") else None)
        quadro = np.asarray(self.tela.ultimo_frame)
        altura, largura = quadro.shape[:2]
        if original:
            escala = 1
        elif self.tela_cheia:
            disponivel = max(1, self.previa.winfo_width() - self.lateral.winfo_reqwidth())
            escala = min(disponivel / largura, self.previa.winfo_height() / altura)
        else:
            escala = min(1, 1100 / largura, 650 / altura)
        if escala != 1:
            quadro = cv.resize(quadro, None, fx=escala, fy=escala, interpolation=cv.INTER_LINEAR)
        reduzida = cv.cvtColor(quadro, cv.COLOR_BGRA2BGR)
        if self.area:
            x, y, direita, base = self.area
            cv.rectangle(reduzida, (round(x*escala), round(y*escala)),
                         (round((direita-1)*escala), round((base-1)*escala)), (200, 200, 200), 1)
        for item in self.leituras:
            x, _, w, _ = item.caixa
            y = item.topo_corpo
            cv.rectangle(reduzida, (round(x*escala), round(y*escala)),
                         (round((x+w-1)*escala), round((y+item.altura_corpo-1)*escala)), (0, 255, 255), 1)
        dx, sy, dy = self.transformacao_m1
        if canal:
            for borda in (canal.superior.y, canal.inferior.y, canal.meio):
                a = round((canal.inicio+dx)*escala), round((borda(canal.inicio)*sy+dy)*escala)
                b = round((canal.fim+dx)*escala), round((borda(canal.fim)*sy+dy)*escala)
                cor = (140, 136, 106) if borda == canal.meio else (218, 194, 96)
                cv.line(reduzida, a, b, cor, 1, cv.LINE_AA)
        x_atual = self.ativo[0] if self.ativo else None
        if x_atual is None and isinstance(self.marcacoes_m1, MarcacoesM1):
            x_atual = self.marcacoes_m1.x + dx
        for linha in self.linhas or ([self.rompimento[0]] if self.rompimento else []):
            cor = (255, 176, 45) if linha.tipo == "LTA" else (176, 93, 255)
            if linha.rompida:
                if not self.regiao or self.regiao.origem_diagonal != linha.tipo:
                    continue
                cor = (170, 170, 170)
            x = linha.contatos[0][0]
            fim = x_atual if x_atual is not None else self.leituras[-1].caixa[0]
            if self.rompimento and not linha.rompida:
                fim = self.rompimento[1]
                cor = (170, 170, 170)
            tx, ty, deslocamento = self.transformacao_m1 if self.rompimento and not linha.rompida else (0, 1, 0)
            a = round((x+tx)*escala), round((linha.y(x)*ty+deslocamento)*escala)
            b = round((fim+tx)*escala), round((linha.y(fim)*ty+deslocamento)*escala)
            cv.line(reduzida, a, b, cor, 2, cv.LINE_AA)
            for cx, _ in linha.contatos:
                cv.circle(reduzida, (round((cx+tx)*escala), round((linha.y(cx)*ty+deslocamento)*escala)), 3, cor, -1)
            pos = (a[0], max(16, min(a[1] + (19 if linha.tipo == "LTA" else -9), reduzida.shape[0]-4)))
            for tinta, esp in [((10, 10, 10), 3), (cor, 1)]:
                texto = "RRC " + linha.tipo if linha.rompida else linha.tipo + (" rompida" if self.rompimento else "")
                cv.putText(reduzida, texto, pos, cv.FONT_HERSHEY_SIMPLEX, .5, tinta, esp, cv.LINE_AA)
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
            x = round((pivo.candle.caixa[0] + pivo.candle.caixa[2] / 2 + dx) * escala)
            lado = -1 if pivo.topo else 1
            y = round((pivo.y*sy+dy) * escala) + lado * 3
            cor = (30, 160, 255) if pivo.topo else (255, 145, 210)
            pontos = np.array([(x, y), (x-5, y+lado*8), (x+5, y+lado*8)], np.int32)
            cv.fillConvexPoly(reduzida, pontos, cor, cv.LINE_AA)
            cv.polylines(reduzida, [pontos], True, (15, 15, 15), 1, cv.LINE_AA)
        if self.regiao and x_atual is not None:
            x = round(x_atual*escala)
            y = round(self.regiao.y*escala)
            cv.line(reduzida, (x-36,y), (x+36,y), (255,217,117), 2, cv.LINE_AA)
        if self.ativo and self.marcacoes_m1 and self.marcacoes_m1.marca:
            _, sy, dy = self.transformacao_m1
            testes.desenhar_marca(reduzida, self.marcacoes_m1.marca, self.ativo, escala, sy, dy)
            return reduzida
        if original and self.candle_disponivel():
            testes.destacar_padrao(reduzida, self.quadro_anterior, self.leitura.padrao,
                                   self.transformacao_m1, self.ativo)
        if self.ativo:
            x, y, w = self.ativo
            centro = (round(x * escala), round(y * escala))
            raio = max(7, round(w * escala / 2) + 3)
            cv.drawMarker(reduzida, centro, (205, 205, 205), cv.MARKER_CROSS, raio, 1)
            numero = self.abertura.id_atual.split(":")[-1]
            legenda = f"M1 #{numero}"
            cor = (255, 220, 50)
            if self.entrada and self.entrada_disponivel():
                legenda += f" {self.entrada}"
                cor = (90, 240, 100) if self.entrada == "COMPRA" else (100, 100, 255)
            largura_texto = cv.getTextSize(legenda, cv.FONT_HERSHEY_SIMPLEX, .48, 1)[0][0]
            pos = (max(0, min(centro[0]-32, reduzida.shape[1]-largura_texto-3)),
                   max(15, centro[1]-raio-6))
            for tinta, esp in [((10, 10, 10), 3), (cor, 1)]:
                cv.putText(reduzida, legenda, pos, cv.FONT_HERSHEY_SIMPLEX, .48, tinta, esp, cv.LINE_AA)
        return reduzida

    def fechar_previa(self):
        self.previa_pendente = False
        if self.previa is not None:
            self.previa.destroy()
            self.previa = None
            self.foto = None

    def capturar(self):
        self.agendamento = None
        inicio = perf_counter()
        try:
            frame = self.tela.capturar(self.monitor)
            if frame is None and isinstance(self.tela, CapturaJanela):
                if self.tela.sem_imagem():
                    self.zoom.configure(text="Aguardando imagem\nRestaure a plataforma", fg="#ffcb76")
                    self.ver.configure(state="disabled")
                    self.fechar_previa()
                    self.testes.interromper()
                    self.atualizar_testes()
                    self.quadro_anterior = []
                    self.entrada = None
                    self.abertura.anterior = None
                    self.marcacoes_m1 = None
                    self.rastreador = RastreadorM1()
                self.agendamento = self.janela.after(100, self.capturar)
                return
            if isinstance(self.tela, CapturaJanela):
                self.ver.configure(state="normal")
            instante = inicio
            if isinstance(self.tela, CapturaJanela) and getattr(self.tela, "ultima", None) is not None:
                instante = self.tela.ultima
            local = datetime.now().astimezone() - timedelta(seconds=perf_counter()-instante)
            self.instante_frame = local.isoformat()
            self.area, self.leituras = analisar_monitor(frame)
            preco = ler_preco(frame, self.area)
            self.eixo = calibrar(frame, self.area, preco)
            leitura = ler_hora(frame) if self.area else None
            primeira_sincronia = self.relogio.sincronizado is None
            horario = self.relogio.atualizar(local, instante, leitura)
            if primeira_sincronia and self.relogio.sincronizado:
                self.abertura.sincronizar_inicio(horario)
            amostra = self.tela.amostra_anterior if isinstance(self.tela, CapturaJanela) else None
            self.ativo = self.rastreador.atualizar(frame, self.area, self.leituras, amostra=amostra)
            aviso, adequado = orientar_zoom(self.area, self.leituras)
            self.zoom.configure(text=aviso, fg=VERDE if adequado else "#ffcb76")
            fechados = self.leituras[:-1]
            if self.ativo:
                x, _, w = self.ativo
                fechados = [c for c in self.leituras if centro(c) < x - .7 * w]
            ref = (horario, self.ativo[0]) if self.ativo else None
            self.m15 = reconstruir_m15(fechados, ref, self.eixo)
            visual = bool(ref) or sequencia_visual(self.leituras)
            trecho = fechados[-60:]
            avancos = avancos_mesmo_grafico(self.quadro_anterior, trecho) if visual else None
            memoria = self.marcacoes_m1
            escala_m1 = None
            if isinstance(memoria, MarcacoesM1):
                escala_m1 = memoria.escala_atual(trecho, self.ativo)
                if not self.ativo and escala_m1 is None:
                    # Sem o ponto luminoso, o detector pode ter omitido a vela aberta.
                    escala_m1 = memoria.escala_atual(self.leituras[-60:], None)
            self.transformacao_m1 = escala_m1 or (0, 1, 0)
            if escala_m1 is not None:
                self.linhas, self.zonas, self.regiao = memoria.projetar(
                    escala_m1, self.ativo, self.tendencia)
                continuar = bool(ref) and self.tendencia in ("ALTA", "BAIXA", "LATERAL")
                avancos = 0
            else:
                self.marcacoes_m1 = None
                ativas, _ = acompanhar_diagonais(fechados, incluir_rrc=False) if visual else ((), ())
                self.estrutura = analisar_estrutura(trecho, ativas) if visual and len(trecho) >= 30 else None
                self.linhas = ativas
                self.rompimento = rompimento_recente(trecho) if visual and not self.linhas else None
                guia = projetar_linha(self.linha_guia, self.quadro_anterior, trecho, avancos)
                anterior = self.tendencia if avancos is not None else None
                self.qualidade = (classificar_grafico(trecho, estrutura=self.estrutura,
                                  anterior=self.qualidade if avancos is not None else None,
                                  extremos=extremos_m15(trecho, ref)) if visual else None)
                if self.qualidade not in ("MÉDIO", "BOM"):
                    self.tendencia = None
                elif avancos != 0 or anterior is None:
                    self.tendencia = classificar_tendencia(
                        trecho, self.qualidade, self.estrutura, anterior=anterior, linha=guia)
                tipo = {"ALTA": "LTA", "BAIXA": "LTB"}.get(self.tendencia)
                self.linha_guia = guia if tipo and self.tendencia == anterior else None
                if tipo and not self.linha_guia:
                    self.linha_guia = next((l for l in ativas if l.tipo == tipo), None)
                self.quadro_anterior = trecho if visual else []
                continuar = bool(ref) and self.tendencia in ("ALTA", "BAIXA", "LATERAL")
                respeitadas = []
                chaves = referencias(trecho[:-1]) if continuar else ()
                canal = self.estrutura.canal if self.estrutura else None
                self.zonas = (zonas(trecho, referencia=ref, por_corpos=True,
                                    respeitadas=respeitadas) if continuar else [])
                self.regiao = (selecionar_regiao(trecho, self.tendencia, respeitadas, ativas,
                                                 (), *self.ativo[:2], canal=canal,
                                                 chaves=chaves) if continuar else None)
                self.pivos = identificar_pivos(trecho) if continuar else []
                if ref and len(trecho) >= 30:
                    self.marcacoes_m1 = MarcacoesM1(trecho, self.ativo[0], ativas,
                                                   self.zonas, respeitadas, self.regiao, (), canal, chaves)
                    if continuar:
                        self.marcacoes_m1.contatos_simulados = preparar(
                            trecho, self.tendencia, self.estrutura.forca, ativas, respeitadas, self.ativo[0])
                self.medidas = ia_local.medidas(self.quadro_anterior)
                self.leitura = None
                self.entrada = None
            if not continuar or not self.regiao_disponivel() or (self.regiao and self.regiao.origem_diagonal):
                self.leitura = None
            elif self.leitura is None:
                _, escala, dy = self.transformacao_m1
                self.leitura = estudar(self.quadro_anterior, self.tendencia, (self.ativo[1]-dy)/escala,
                                       incluir_rrc=False)
            ia = self.principal.ia
            campos = ["Gráfico"]
            if self.qualidade in ("MÉDIO", "BOM") and self.tendencia:
                campos.append("Tendência")
            if self.regiao_disponivel():
                campos.append("Região")
            if self.candle_disponivel():
                campos.append("Candle")
            if escala_m1 is None or self.cache_ia != (ia.versao, campos):
                self.sugestoes = ia.sugerir(self.medidas, campos)
                self.cache_ia = (ia.versao, campos)
            total_anterior = self.abertura.total
            self.abertura.atualizar(self.ativo, fechados, instante, horario, escala=self.eixo,
                                    avaliar_sinal=False)
            memoria = self.marcacoes_m1
            self.entrada = None
            if continuar and memoria and memoria.contatos_simulados:
                virada = self.abertura.total != total_anterior and self.abertura.ultimo_fechado is not None
                segundo = horario.second + horario.microsecond/1e6
                minuto = horario.replace(second=0, microsecond=0)
                if memoria.marca is None and self.minuto_marcado != minuto:
                    _, sy, dy = self.transformacao_m1
                    memoria.marca = detectar(memoria.contatos_simulados, (self.ativo[1]-dy)/sy,
                                             segundo, virada)
                if memoria.marca:
                    self.minuto_marcado = minuto
                    self.entrada = memoria.marca.direcao
            self.leituras = self.abertura.ids.atribuir(self.leituras, self.ativo, self.abertura.total)
            if self.testes.ativo:
                valores = self.dados_painel()
                if isinstance(self.tela, CapturaJanela):
                    valores["Janela"] = str(self.monitor.hwnd)
                try:
                    if self.testes.pendente:
                        confirmada = self.abertura.ultimo_fechado
                        ultima = next((c for c in reversed(self.leituras)
                                       if confirmada and c.identificador == confirmada.identificador
                                       and fechados and c.caixa == fechados[-1].caixa), None)
                        self.testes.fechar_entrada(
                            inicio, ultima, fechados[:-1],
                            lambda: cv.cvtColor(np.asarray(frame), cv.COLOR_BGRA2BGR))
                    self.testes.observar(inicio, valores, avancos is not None,
                                         lambda: self.quadro_marcado(original=True),
                                         medidas=self.medidas, ocorrencia=self.abertura.id_atual,
                                         memoria=memoria)
                except (OSError, cv.error) as erro:
                    self.testes.ativo = False
                    self.testes.interromper()
                    messagebox.showerror("Testes desativados", f"Falha ao salvar o print. {erro}",
                                         parent=self.janela)
                self.atualizar_testes()
            if self.previa is not None:
                # Reserve o tempo de desenho para a mudança de vela. Atualize
                # imediatamente uma entrada ou a remoção da entrada anterior.
                varias = len(self.principal.paineis) > 1
                critico = varias and (horario.second >= 59 or horario.second < 3)
                mudou = self.abertura.total != total_anterior or self.entrada != self.entrada_exibida
                if mudou or not varias or (not critico and inicio-self.ultimo_desenho >= .9):
                    self.atualizar_previa()
                    self.ultimo_desenho = inicio
            elif self.previa_pendente:
                self._mostrar_previa()
        except Exception as erro:
            self.parar()
            messagebox.showerror("Falha no monitoramento", str(erro), parent=self.principal.janela)
            if self.principal is not self:
                self.janela.destroy()
            return
        # Com vários gráficos, temporizadores sempre vencidos impedem o Tk de
        # desenhar janelas novas. Deixe a fila de desenho avançar a cada ciclo.
        def reagendar():
            espera = 1 / FPS - (perf_counter() - inicio)
            self.agendamento = self.janela.after(max(1, round(espera * 1000)), self.capturar)
        self.agendamento = self.janela.after_idle(reagendar)

    def parar(self):
        if isinstance(self.tela, CapturaJanela):
            self.principal.paineis.pop(self.tela.janela.hwnd, None)
            self.tela.fechar()
            self.tela = self.tela_base
        self.janela.title("Visual Trading")
        self.ver.configure(state="normal")
        self.botao_janela.pack_forget()
        self.testes.interromper()
        self.atualizar_testes()
        self.botao_testes.pack_forget()
        self.regiao = None
        self.entrada = None
        self.minuto_marcado = None
        self.leitura = None
        self.sugestoes = {}
        self.marcacoes_m1 = None
        self.quadro_anterior = []
        self.linha_guia = None
        self.fechar_previa()
        self.m15 = None
        self.linhas = ()
        self.qualidade = None
        self.estrutura = self.tendencia = None
        self.zonas = []
        self.pivos = []
        self.rompimento = None
        self.ver.pack_forget()
        self.botao_treino.pack_forget()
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
        self.titulo.configure(text="Selecionar fonte")
        self.opcoes.pack(padx=32, pady=22)
        self.estado.configure(text="Monitoramento parado")
        self.estado.pack(padx=24, pady=(0, 22))
        self.botao_janela.configure(text="Escolher janela")
        self.botao_janela.pack(pady=(0, 10))
        self.botao_treino.pack(pady=(0, 16))
        self.botao_testes.pack(pady=(0, 16))

    def fechar(self):
        for painel in list(self.paineis.values()):
            if painel is not self:
                painel.fechar()
        self.parar()
        self.janela.destroy()


def iniciar():
    ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
    with ScreenCapture() as tela:
        janela = tk.Tk()
        Painel(janela, tela)
        janela.mainloop()
