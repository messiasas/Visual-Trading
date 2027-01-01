"""Galeria local para comparar o painel com a avaliação do usuário."""
import tkinter as tk
from tkinter import messagebox, ttk

import cv2 as cv

import avaliacoes as base

FUNDO = "#101824"
AZUL = "#21354b"
VERDE = "#75e1bd"
VAZIO = "Não avaliado"


class Galeria:
    def __init__(self, painel):
        self.painel = painel
        self.arquivos = base.listar()
        if not self.arquivos:
            messagebox.showinfo("Prints de testes", "Nenhum PNG em prints_testes.", parent=painel.treino)
            return
        janela = self.janela = tk.Toplevel(painel.treino, bg=FUNDO)
        janela.title("Treinamento · Prints de testes")
        janela.geometry(f"{int(janela.winfo_screenwidth()*.9)}x{int(janela.winfo_screenheight()*.88)}")
        janela.protocol("WM_DELETE_WINDOW", self.fechar)
        janela.resizable(True, True)
        janela.bind("<F11>", lambda _: self.tela_cheia())
        janela.bind("<Escape>", lambda _: self.tela_cheia(False))
        janela.grab_set()
        self.imagem = None
        self.ponto = None
        topo = tk.Frame(janela, bg=FUNDO)
        topo.pack(fill="x", padx=12, pady=8)
        self.anterior = self.botao(topo, "Anterior", lambda: self.mover(-1))
        self.proximo = self.botao(topo, "Próximo", lambda: self.mover(1))
        self.salvar_btn = self.botao(topo, "Salvar e avançar", self.salvar)
        self.salvar_btn.configure(bg=VERDE, fg=FUNDO)
        self.botao(topo, "Resumo", lambda: messagebox.showinfo(
            "Avaliações salvas", "Comparação de classes e motivos mais frequentes nas divergências\n\n"
            + base.resumo(), parent=janela))
        self.expandir = self.botao(topo, "Tela cheia (F11)", self.tela_cheia)
        self.status = tk.Label(topo, bg=FUNDO, fg="white")
        self.status.pack(side="left", padx=10)
        rodape = tk.Frame(janela, bg=FUNDO)
        rodape.pack(side="bottom", fill="x", padx=12, pady=8)
        self.campos = {}
        for pos, (campo, opcoes) in enumerate(base.CLASSES.items()):
            bloco = tk.Frame(rodape, bg=FUNDO)
            colunas = 4 if janela.winfo_screenwidth() >= 1300 else 2
            rodape.columnconfigure(pos % colunas, weight=1, uniform="campos")
            bloco.grid(row=pos//colunas, column=pos%colunas, sticky="ew", padx=5)
            titulo = tk.Label(bloco, bg=FUNDO, fg=VERDE, font=("Segoe UI", 10, "bold"))
            titulo.pack(anchor="w")
            linha = tk.Frame(bloco, bg=FUNDO)
            linha.pack(fill="x", pady=4)
            lista = ttk.Combobox(linha, values=(VAZIO,) + opcoes, state="readonly", width=16)
            lista.configure(width=12)
            lista.pack(side="left", fill="x", expand=True)
            botao = self.botao(linha, "Motivos (0)", lambda c=campo: self.editar(c))
            tk.Label(bloco, text="Observação opcional", bg=FUNDO, fg="#b9c9db").pack(anchor="w")
            nota = tk.Entry(bloco, bg=AZUL, fg="white", insertbackground="white", relief="flat")
            nota.pack(fill="x", ipady=4)
            self.campos[campo] = titulo, lista, botao, nota, []
        self.campos["Região"][1].bind("<<ComboboxSelected>>", self.atualizar_ponto)
        self.tela = tk.Canvas(janela, bg="#080f18", highlightthickness=0)
        self.tela.pack(fill="both", expand=True)
        self.tela.bind("<Configure>", self.desenhar)
        self.tela.bind("<Button-1>", self.marcar)
        self.tela.bind("<Button-3>", self.limpar)
        self.abrir(0)

    def tela_cheia(self, ativa=None):
        if ativa is None:
            ativa = not self.janela.attributes("-fullscreen")
        self.janela.attributes("-fullscreen", ativa)
        self.expandir.configure(text="Restaurar (Esc)" if ativa else "Tela cheia (F11)")

    def botao(self, pai, nome, comando):
        b = tk.Button(pai, text=nome, command=comando, bg=AZUL, fg="white",
                      relief="flat", padx=10, pady=4, cursor="hand2")
        b.pack(side="left", padx=3)
        return b

    def abrir(self, indice):
        self.indice = indice
        caminho = self.arquivos[indice]
        self.anterior.configure(state="normal" if indice else "disabled")
        ultimo = indice == len(self.arquivos)-1
        self.proximo.configure(state="disabled" if ultimo else "normal")
        self.salvar_btn.configure(text="Salvar" if ultimo else "Salvar e avançar")
        try:
            self.imagem, self.png, self.dados = base.abrir(caminho)
        except (OSError, ValueError, cv.error) as erro:
            self.imagem = None
            self.dados = dict(avaliacoes={}, painel={})
            self.status.configure(text=f"{indice+1}/{len(self.arquivos)} · {erro}")
        else:
            estado = "Avaliado" if self.dados["avaliacoes"] else "Pendente"
            self.status.configure(text=f"{indice+1}/{len(self.arquivos)} · {caminho.parent.name} · {estado}")
        self.salvar_btn.configure(state="disabled" if self.imagem is None else "normal")
        for campo, (titulo, lista, botao, nota, motivos) in self.campos.items():
            item = self.dados["avaliacoes"].get(campo, {})
            original = self.dados["painel"].get(campo, "Leitura indisponível")
            titulo.configure(text=f"{campo}  ·  App: {original or '—'}")
            lista.set(item.get("classe", VAZIO))
            nota.delete(0, "end")
            nota.insert(0, item.get("nota", ""))
            motivos[:] = item.get("motivos", [])
            botao.configure(text=f"Motivos ({len(motivos)})")
        self.ponto = self.dados["avaliacoes"].get("Região", {}).get("ponto_px")
        self.inicial = self.valores()
        self.desenhar()

    def desenhar(self, evento=None):
        tela = self.tela
        tela.delete("all")
        if self.imagem is None:
            return
        h, w = self.imagem.shape[:2]
        largura, altura = tela.winfo_width(), tela.winfo_height()
        escala = min(largura/w, (altura-24)/h)
        if escala <= 0:
            return
        a, b = max(1, round(w*escala)), max(1, round(h*escala))
        x, y = (largura-a)//2, (altura-24-b)//2
        self.area = x, y, a/w, b/h
        mini = cv.resize(self.imagem, (a, b), interpolation=cv.INTER_AREA)
        self.foto = tk.PhotoImage(data=cv.imencode(".ppm", mini)[1].tobytes(), format="PPM")
        tela.create_image(x, y, image=self.foto, anchor="nw")
        if self.ponto:
            px, py = self.ponto
            cx, cy = x+px*a/w, y+py*b/h
            tela.create_oval(cx-8, cy-8, cx+8, cy+8, outline="#ffce55", width=3)
        tela.create_text(largura//2, altura-12, fill="white",
                         text="Salvar sem escolher classes confirma o painel. Para marcar uma região, selecione o tipo e clique. Botão direito limpa.")

    def marcar(self, evento):
        if self.imagem is None or self.campos["Região"][1].get() in (VAZIO, "SEM REGIÃO"):
            return
        x, y, sx, sy = self.area
        px, py = int((evento.x-x)//sx), int((evento.y-y)//sy)
        if 0 <= px < self.dados["largura"] and 0 <= py < self.dados["altura"]-68:
            self.ponto = [px, py]
            self.desenhar()

    def atualizar_ponto(self, evento):
        if evento.widget.get() in (VAZIO, "SEM REGIÃO"):
            self.limpar()

    def limpar(self, evento=None):
        self.ponto = None
        self.desenhar()

    def editar(self, campo):
        _, _, botao, _, motivos = self.campos[campo]
        novos = self.painel.escolher_motivos(motivos, base.MOTIVOS[campo], self.janela)
        self.janela.grab_set()
        if novos is not None:
            motivos[:] = novos
            botao.configure(text=f"Motivos ({len(motivos)})")

    def valores(self):
        itens = {}
        for campo, (_, lista, _, nota, motivos) in self.campos.items():
            if lista.get() != VAZIO or motivos or nota.get().strip():
                itens[campo] = dict(classe=lista.get(), motivos=list(motivos), nota=nota.get().strip())
        if self.ponto and "Região" in itens:
            itens["Região"]["ponto_px"] = self.ponto
        return itens

    def descartar(self):
        return self.inicial == self.valores() or messagebox.askyesno(
            "Alterações pendentes", "Descartar as alterações deste print?", parent=self.janela)

    def fechar(self):
        if self.descartar():
            self.janela.destroy()

    def mover(self, passo):
        if self.descartar():
            self.abrir(self.indice + passo)

    def salvar(self):
        itens = self.valores()
        confirmar = all(item["classe"] == VAZIO for item in itens.values())
        try:
            if confirmar:
                for campo, classe in self.dados["painel"].items():
                    if campo == "Região" and classe is None:
                        classe = "SEM REGIÃO"
                    if classe in base.CLASSES[campo]:
                        item = itens.setdefault(campo, dict(motivos=[], nota=""))
                        item["classe"] = classe
                if not itens:
                    raise ValueError("Sem leitura do painel para confirmar. Escolha uma classe manualmente.")
            for campo, item in itens.items():
                if item["classe"] == VAZIO:
                    raise ValueError(f"Escolha a classificação de {campo} para salvar a justificativa.")
            base.salvar(self.png, dict(self.dados, avaliacoes=itens))
        except (OSError, ValueError) as erro:
            messagebox.showwarning("Avaliação não salva", str(erro), parent=self.janela)
            return
        self.inicial = itens
        if self.indice + 1 < len(self.arquivos):
            self.abrir(self.indice + 1)
        else:
            if confirmar:
                for campo, item in itens.items():
                    self.campos[campo][1].set(item["classe"])
            self.status.configure(text="Avaliação salva · Fim da lista")
