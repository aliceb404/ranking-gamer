"""Interface gráfica (Tkinter) do ranking com Árvore Binária de Busca.

Execute: python interface.py
Não precisa instalar nada: o Tkinter já vem com o Python.

Toda a lógica continua em abb.py / ranking.py. Este arquivo só desenha a
árvore e mostra, a cada operação, o caminho que ela percorreu na ABB.

Para não virar uma bagunça com centenas de nós, a árvore é desenhada só até
um número de níveis; o que fica abaixo vira uma caixinha "+N" (subárvore
recolhida com N nós). O caminho da última operação é sempre aberto.
"""
import math
import os
import random
import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from jogador import LIGAS
from ranking import Ranking

PASTA = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_CSV = os.path.join(PASTA, "jogadores.csv")

# ------------------------------------------------------------------ visual
FUNDO = "#eef1f6"
CARTAO = "#ffffff"
TEXTO = "#1f2937"
SUAVE = "#6b7280"
DESTAQUE = "#4f46e5"
DESTAQUE_ESCURO = "#4338ca"
DESTAQUE_CLARO = "#eef2ff"
CABECALHO = "#1e1b4b"
CABECALHO_CHIP = "#312e81"
CABECALHO_TEXTO = "#c7d2fe"
COR_CAMINHO = "#ef4444"
HALO_CAMINHO = "#fee2e2"
COR_ALVO = "#10b981"
HALO_ALVO = "#d1fae5"
FUNDO_ARVORE = "#fbfcfe"
CORES_LIGA = {  # liga: (preenchimento, contorno)
    "Bronze": ("#f6cfae", "#b8733a"),
    "Prata": ("#e2e8f0", "#64748b"),
    "Ouro": ("#fde68a", "#b7791f"),
    "Diamante": ("#bae6fd", "#0284c7"),
}

RAIO = 22
ESPACO_Y = 78             # distância vertical entre níveis
ESPACO_X_MIN = 62         # distância horizontal mínima entre itens
ESPACO_X_MAX = 130
MARGEM_X = 90             # espaço à esquerda para as guias "nível N"
MARGEM_Y = 50
MAX_ALVOS_ABERTOS = 30    # acima disso, não abre o caminho de cada resultado

NOMES = ["Ana", "Bia", "Caio", "Davi", "Duda", "Enzo", "Gabi", "Hugo", "Iara",
         "Joao", "Lara", "Leo", "Malu", "Nina", "Rafa", "Theo", "Vitor", "Yuri"]

# Conjuntos de dados do cabeçalho: texto -> método que carrega
DADOS = {
    "Exemplo: 15 jogadores aleatórios": "exemplo_pequeno",
    "Pior caso: 15 inseridos em ordem": "pior_caso",
    "CSV: 500 jogadores": "carregar_csv",
    "Vazio": "limpar",
}

# Operações do painel: (método, texto, campos necessários, explicação).
# Linhas ("#", título) são só os títulos dos grupos.
OPERACOES = [
    ("#", "Jogador"),
    ("cadastrar", "Inserir", ["nick", "pontos"],
     "Desce da raiz comparando a chave (pontos, nickname): menor vai para a "
     "esquerda, maior para a direita, até achar um lugar vazio. O(h)."),
    ("buscar", "Buscar", ["nick"],
     "Acha a pontuação pelo dicionário em O(1) e desce a ABB até o nó. O(h)."),
    ("atualizar", "Atualizar pontos", ["nick", "pontos"],
     "Remove o nó, muda a pontuação e reinsere. A chave nunca muda com o nó "
     "dentro da árvore, senão ele ficaria no lugar errado."),
    ("banir", "Remover (banir)", ["nick"],
     "Três casos: folha (só sai), um filho (o filho sobe) ou dois filhos "
     "(troca pelo sucessor em ordem)."),
    ("#", "Partidas"),
    ("simular", "Simular partida", ["venc", "perd"],
     "Vencedor +25, perdedor −25. Como a pontuação é a chave, os dois são "
     "removidos e reinseridos."),
    ("matchmaking", "Oponente mais próximo", ["nick"],
     "Olha o predecessor e o sucessor em ordem e escolhe o de menor "
     "diferença de pontos. O(h)."),
    ("#", "Consultas"),
    ("top_n", "Top N", ["n"],
     "Percurso em ordem invertido (direita → raiz → esquerda), parando no "
     "N-ésimo. O(h + N)."),
    ("filtrar_liga", "Jogadores de uma liga", ["liga"],
     "Busca por intervalo: pula subárvores inteiras fora da faixa da liga. O(h + k)."),
    ("filtrar_faixa", "Faixa de pontuação", ["faixa"],
     "Busca por intervalo com limites escolhidos por você. O(h + k)."),
    ("lider_lanterna", "Líder e lanterna", [],
     "Líder = descer sempre à direita. Lanterna = descer sempre à esquerda. O(h)."),
]


def caminho_ate(arvore, chave):
    """Nós visitados pela busca na ABB até chegar em 'chave'.

    Refaz a mesma descida de ABB._localizar, mas guardando cada nó visitado,
    para a interface poder pintar o caminho.
    """
    visitados = []
    atual = arvore.raiz
    while atual is not None:
        visitados.append(atual)
        if atual.chave == chave:
            break
        atual = atual.esquerda if chave < atual.chave else atual.direita
    return visitados


def tamanhos_subarvores(raiz):
    """id(nó) -> quantidade de nós na subárvore dele (pós-ordem iterativa)."""
    tamanho = {}
    pilha = [(raiz, False)]
    while pilha:
        no, visitado = pilha.pop()
        if no is None:
            continue
        if visitado:
            esq = tamanho[id(no.esquerda)] if no.esquerda else 0
            dir_ = tamanho[id(no.direita)] if no.direita else 0
            tamanho[id(no)] = 1 + esq + dir_
        else:
            pilha.append((no, True))
            pilha.append((no.esquerda, False))
            pilha.append((no.direita, False))
    return tamanho


def retangulo_arredondado(canvas, x1, y1, x2, y2, raio, **opcoes):
    pontos = [x1 + raio, y1, x2 - raio, y1, x2, y1, x2, y1 + raio,
              x2, y2 - raio, x2, y2, x2 - raio, y2, x1 + raio, y2,
              x1, y2, x1, y2 - raio, x1, y1 + raio, x1, y1]
    return canvas.create_polygon(pontos, smooth=True, **opcoes)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ranking Competitivo — Árvore Binária de Busca")
        self.geometry("1280x800")
        self.minsize(1000, 640)
        self.configure(bg=FUNDO)
        self._configurar_fontes()
        self._configurar_estilos()
        self.ranking = Ranking()
        self.destaque_caminho = []  # objetos No percorridos pela operação
        self.destaque_alvo = set()  # nicknames em destaque (verde)
        self.abertos = set()        # id dos nós que devem aparecer mesmo fundos
        self._redesenho = None
        self._montar_tela()
        self.exemplo_pequeno()

    # ================================================================ visual
    def _configurar_fontes(self):
        disponiveis = set(tkfont.families())
        familia = next((f for f in ("Segoe UI", "Inter", "Ubuntu", "Helvetica Neue",
                                    "Arial") if f in disponiveis), None)
        for nome in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            fonte = tkfont.nametofont(nome)
            if familia:
                fonte.configure(family=familia)
            fonte.configure(size=10)
        self.familia = familia or tkfont.nametofont("TkDefaultFont").actual("family")

    def _f(self, tamanho=10, peso="normal"):
        return (self.familia, tamanho, peso)

    def _configurar_estilos(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=CARTAO, foreground=TEXTO, font=self._f(10))
        s.configure("TFrame", background=CARTAO)
        s.configure("TLabel", background=CARTAO, foreground=TEXTO)
        s.configure("Suave.TLabel", foreground=SUAVE)
        s.configure("Passo.TLabel", foreground=DESTAQUE, font=self._f(10, "bold"))
        s.configure("Grupo.TLabel", foreground="#9ca3af", font=self._f(8, "bold"))

        # Operações: parecem itens de menu; a escolhida fica destacada.
        s.configure("Op.Toolbutton", background=CARTAO, foreground=TEXTO,
                    anchor="w", padding=(14, 4), relief="flat", borderwidth=0)
        s.map("Op.Toolbutton",
              background=[("selected", DESTAQUE_CLARO), ("active", "#f3f4f6")],
              foreground=[("selected", DESTAQUE)])

        s.configure("Acao.TButton", background=DESTAQUE, foreground="white",
                    font=self._f(11, "bold"), padding=(10, 10), borderwidth=0,
                    focusthickness=0, focuscolor=DESTAQUE)
        s.map("Acao.TButton", background=[("pressed", CABECALHO),
                                          ("active", DESTAQUE_ESCURO)])

        for widget in ("TEntry", "TCombobox", "TSpinbox"):
            s.configure(widget, fieldbackground="#f9fafb", bordercolor="#d1d5db",
                        lightcolor="#d1d5db", darkcolor="#d1d5db", padding=5,
                        arrowcolor=SUAVE)
            s.map(widget, bordercolor=[("focus", DESTAQUE)],
                  lightcolor=[("focus", DESTAQUE)])
        s.map("TCombobox", fieldbackground=[("readonly", "#f9fafb")])

        s.configure("TNotebook", background=CARTAO, borderwidth=0)
        s.configure("TNotebook.Tab", background="#f3f4f6", foreground=SUAVE,
                    padding=(18, 7), borderwidth=0)
        s.map("TNotebook.Tab", background=[("selected", DESTAQUE_CLARO)],
              foreground=[("selected", DESTAQUE)])

        s.configure("Treeview", background=CARTAO, fieldbackground=CARTAO,
                    rowheight=28, borderwidth=0)
        s.configure("Treeview.Heading", background="#f3f4f6", foreground=SUAVE,
                    font=self._f(9, "bold"), relief="flat", padding=6)
        s.map("Treeview", background=[("selected", DESTAQUE_CLARO)],
              foreground=[("selected", DESTAQUE)])

        for orientacao in ("Vertical", "Horizontal"):
            s.configure(f"{orientacao}.TScrollbar", background="#d1d5db",
                        troughcolor=CARTAO, bordercolor=CARTAO, arrowcolor=SUAVE,
                        lightcolor="#d1d5db", darkcolor="#d1d5db")

    # ================================================================ layout
    def _montar_tela(self):
        self._montar_cabecalho()

        rodape = tk.Frame(self, bg=CARTAO)
        rodape.pack(fill="x", side="bottom", padx=14, pady=(0, 14))
        tk.Frame(rodape, bg=DESTAQUE, width=5).pack(side="left", fill="y")
        self.lbl_status_titulo = tk.Label(rodape, bg=CARTAO, fg=DESTAQUE,
                                          font=self._f(10, "bold"), padx=12, pady=10)
        self.lbl_status_titulo.pack(side="left")
        self.lbl_status = tk.Label(rodape, bg=CARTAO, fg=TEXTO, font=self._f(10),
                                   anchor="w", justify="left", wraplength=1000, pady=10)
        self.lbl_status.pack(side="left", fill="x", expand=True, padx=(0, 12))

        corpo = tk.Frame(self, bg=FUNDO)
        corpo.pack(fill="both", expand=True, padx=14, pady=14)

        lateral = ttk.Frame(corpo, padding=16)
        lateral.pack(side="left", fill="y")
        self._montar_controles(lateral)

        principal = ttk.Frame(corpo, padding=8)
        principal.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self.abas = ttk.Notebook(principal)
        self.abas.pack(fill="both", expand=True)
        self._montar_arvore()
        self._montar_tabela()

    def _montar_cabecalho(self):
        cab = tk.Frame(self, bg=CABECALHO, padx=20, pady=12)
        cab.pack(fill="x")

        titulo = tk.Frame(cab, bg=CABECALHO)
        titulo.pack(side="left")
        tk.Label(titulo, text="Ranking Competitivo", bg=CABECALHO, fg="white",
                 font=self._f(16, "bold")).pack(anchor="w")
        tk.Label(titulo, text="Árvore Binária de Busca  ·  Estruturas de Dados",
                 bg=CABECALHO, fg=CABECALHO_TEXTO, font=self._f(10)).pack(anchor="w")

        dados = tk.Frame(cab, bg=CABECALHO)
        dados.pack(side="left", padx=(40, 0))
        tk.Label(dados, text="CONJUNTO DE DADOS", bg=CABECALHO, fg=CABECALHO_TEXTO,
                 font=self._f(8, "bold")).pack(anchor="w")
        self.cmb_dados = ttk.Combobox(dados, values=list(DADOS), state="readonly", width=32)
        self.cmb_dados.current(0)
        self.cmb_dados.pack(anchor="w", pady=(2, 0))
        self.cmb_dados.bind("<<ComboboxSelected>>",
                            lambda e: getattr(self, DADOS[self.cmb_dados.get()])())

        # Números da árvore (da direita para a esquerda)
        self.chips = {}
        for chave, rotulo in (("ideal", "altura ideal"), ("altura", "altura"),
                              ("n", "jogadores")):
            chip = tk.Frame(cab, bg=CABECALHO_CHIP, padx=18, pady=5)
            chip.pack(side="right", padx=(8, 0))
            valor = tk.Label(chip, text="0", bg=CABECALHO_CHIP, fg="white",
                             font=self._f(16, "bold"))
            valor.pack()
            tk.Label(chip, text=rotulo, bg=CABECALHO_CHIP, fg=CABECALHO_TEXTO,
                     font=self._f(8)).pack()
            self.chips[chave] = valor

    def _linha(self, pai, chave, rotulo):
        """Cria uma linha de campo (escondida até a operação precisar dela)."""
        linha = ttk.Frame(pai)
        ttk.Label(linha, text=rotulo, width=9, style="Suave.TLabel").pack(side="left")
        self.linhas[chave] = linha
        return linha

    def _montar_controles(self, pai):
        # ---- passo 1: escolher a operação
        ttk.Label(pai, text="Passo 1 — Escolha a operação",
                  style="Passo.TLabel").pack(anchor="w")
        self.var_op = tk.StringVar(value="buscar")
        self.info_op = {}
        for item in OPERACOES:
            if item[0] == "#":
                ttk.Label(pai, text=item[1].upper(),
                          style="Grupo.TLabel").pack(anchor="w", pady=(8, 1))
                continue
            metodo, texto, campos, explicacao = item
            self.info_op[metodo] = (campos, explicacao)
            ttk.Radiobutton(pai, text=texto, value=metodo, variable=self.var_op,
                            style="Op.Toolbutton",
                            command=self._trocar_operacao).pack(fill="x")

        # ---- passo 2: preencher (só aparecem os campos da operação escolhida)
        ttk.Label(pai, text="Passo 2 — Preencha",
                  style="Passo.TLabel").pack(anchor="w", pady=(16, 4))
        self.passo2 = ttk.Frame(pai)
        self.passo2.pack(fill="x")
        self.linhas = {}

        self.ent_nick = ttk.Entry(self._linha(self.passo2, "nick", "Nickname"), width=20)
        self.ent_pontos = ttk.Entry(self._linha(self.passo2, "pontos", "Pontos"), width=20)
        self.ent_venc = ttk.Entry(self._linha(self.passo2, "venc", "Vencedor"), width=20)
        self.ent_perd = ttk.Entry(self._linha(self.passo2, "perd", "Perdedor"), width=20)
        self.spn_n = ttk.Spinbox(self._linha(self.passo2, "n", "N"), from_=1, to=10000, width=8)
        self.spn_n.set(5)
        self.cmb_liga = ttk.Combobox(self._linha(self.passo2, "liga", "Liga"),
                                     values=[n for n, _, _ in LIGAS],
                                     state="readonly", width=17)
        self.cmb_liga.current(0)
        linha_faixa = self._linha(self.passo2, "faixa", "Pontos")
        self.ent_min = ttk.Entry(linha_faixa, width=7)
        self.ent_max = ttk.Entry(linha_faixa, width=7)
        for widget in (self.ent_nick, self.ent_pontos, self.ent_venc, self.ent_perd,
                       self.spn_n, self.cmb_liga):
            widget.pack(side="left", fill="x", expand=True)
            widget.bind("<Return>", lambda e: self.executar())
        self.ent_min.pack(side="left")
        ttk.Label(linha_faixa, text=" até ", style="Suave.TLabel").pack(side="left")
        self.ent_max.pack(side="left")
        for widget in (self.ent_min, self.ent_max):
            widget.bind("<Return>", lambda e: self.executar())
        self.lbl_sem_campos = ttk.Label(self.passo2, text="Nada a preencher.",
                                        style="Suave.TLabel")

        # ---- passo 3: executar
        ttk.Button(pai, text="Executar  ▶", style="Acao.TButton",
                   command=self.executar).pack(fill="x", pady=(14, 8))
        self.lbl_explicacao = ttk.Label(pai, wraplength=240, justify="left",
                                        style="Suave.TLabel")
        self.lbl_explicacao.pack(fill="x")

        self._trocar_operacao()

    def _trocar_operacao(self):
        campos, explicacao = self.info_op[self.var_op.get()]
        for linha in self.linhas.values():
            linha.pack_forget()
        self.lbl_sem_campos.pack_forget()
        for chave in campos:
            self.linhas[chave].pack(fill="x", pady=3)
        if not campos:
            self.lbl_sem_campos.pack(anchor="w")
        self.lbl_explicacao.config(text=f"Na árvore: {explicacao}")

    def executar(self):
        getattr(self, self.var_op.get())()

    def _montar_arvore(self):
        quadro = ttk.Frame(self.abas)
        self.abas.add(quadro, text="Árvore")

        barra = ttk.Frame(quadro, padding=(6, 10))
        barra.pack(fill="x")
        ttk.Label(barra, text="Níveis visíveis", style="Suave.TLabel").pack(side="left")
        self.spn_niveis = ttk.Spinbox(barra, from_=1, to=40, width=4,
                                      command=self.desenhar_arvore)
        self.spn_niveis.set(5)
        self.spn_niveis.bind("<Return>", lambda e: self.desenhar_arvore())
        self.spn_niveis.pack(side="left", padx=(6, 18))

        def item_legenda(cor, texto):
            tk.Label(barra, text="●", fg=cor, bg=CARTAO,
                     font=self._f(13)).pack(side="left", padx=(8, 2))
            tk.Label(barra, text=texto, fg=TEXTO, bg=CARTAO,
                     font=self._f(9)).pack(side="left")

        for nome, (_, contorno) in CORES_LIGA.items():
            item_legenda(contorno, nome)
        tk.Frame(barra, bg="#e5e7eb", width=1, height=18).pack(side="left", padx=12)
        item_legenda(COR_CAMINHO, "caminho percorrido")
        item_legenda(COR_ALVO, "resultado")
        tk.Label(barra, text="   [+N] subárvore recolhida", fg=SUAVE, bg=CARTAO,
                 font=self._f(9)).pack(side="left")

        area = ttk.Frame(quadro)
        area.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(area, background=FUNDO_ARVORE, highlightthickness=0)
        sx = ttk.Scrollbar(area, orient="horizontal", command=self.canvas.xview)
        sy = ttk.Scrollbar(area, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(xscrollcommand=sx.set, yscrollcommand=sy.set)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")
        self.canvas.pack(fill="both", expand=True)
        rolar_y = lambda passo: self.canvas.yview_scroll(passo, "units")
        rolar_x = lambda passo: self.canvas.xview_scroll(passo, "units")
        self.canvas.bind("<MouseWheel>", lambda e: rolar_y(-1 if e.delta > 0 else 1))
        self.canvas.bind("<Shift-MouseWheel>", lambda e: rolar_x(-1 if e.delta > 0 else 1))
        self.canvas.bind("<Button-4>", lambda e: rolar_y(-1))  # Linux
        self.canvas.bind("<Button-5>", lambda e: rolar_y(1))
        self.canvas.bind("<Configure>", lambda e: self._agendar_redesenho())

    def _montar_tabela(self):
        quadro = ttk.Frame(self.abas, padding=(0, 8, 0, 0))
        self.abas.add(quadro, text="Tabela")
        self.lbl_tabela = ttk.Label(quadro, padding=(6, 4, 6, 8), style="Suave.TLabel")
        self.lbl_tabela.pack(fill="x")
        colunas = (("pos", "#", 50), ("nick", "Nickname", 200),
                   ("pontos", "Pontos", 90), ("liga", "Liga", 110), ("vd", "V / D", 110))
        self.tabela = ttk.Treeview(quadro, columns=[c[0] for c in colunas], show="headings")
        for coluna, titulo, largura in colunas:
            self.tabela.heading(coluna, text=titulo)
            self.tabela.column(coluna, width=largura, anchor="center")
        self.tabela.tag_configure("par", background="#f9fafb")
        sy = ttk.Scrollbar(quadro, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=sy.set)
        sy.pack(side="right", fill="y")
        self.tabela.pack(fill="both", expand=True)
        self.tabela.bind("<<TreeviewSelect>>", self._selecionou_linha)

    # ============================================================== desenho
    def _agendar_redesenho(self):
        if self._redesenho is not None:
            self.after_cancel(self._redesenho)
        self._redesenho = self.after(120, self.desenhar_arvore)

    def _niveis(self):
        try:
            return max(1, int(self.spn_niveis.get()))
        except ValueError:
            return 5

    def _itens_visiveis(self, raiz):
        """Lista, em ordem, do que será desenhado: nós e caixas recolhidas.

        Um filho aparece como nó se estiver dentro dos 'níveis visíveis' ou se
        fizer parte do caminho destacado; senão, vira uma caixa "+N".
        """
        niveis = self._niveis()
        tamanho = tamanhos_subarvores(raiz)
        itens = []

        def visitar(no, nivel, pai):
            item = {"no": no, "nivel": nivel, "pai": pai}

            def filho(f):
                if f is None:
                    return
                if nivel + 1 < niveis or id(f) in self.abertos:
                    visitar(f, nivel + 1, item)
                else:
                    itens.append({"caixa": tamanho[id(f)], "nivel": nivel + 1, "pai": item})

            filho(no.esquerda)
            itens.append(item)
            filho(no.direita)

        visitar(raiz, 0, None)
        return itens

    def desenhar_arvore(self):
        self._redesenho = None
        c = self.canvas
        c.delete("all")
        raiz = self.ranking.arvore.raiz
        if raiz is None:
            c.create_text(c.winfo_width() / 2, 120, font=self._f(12), fill=SUAVE,
                          text="Árvore vazia.\nEscolha \"Inserir\" e cadastre o primeiro jogador.",
                          justify="center")
            c.configure(scrollregion=(0, 0, c.winfo_width(), 240))
            return

        itens = self._itens_visiveis(raiz)

        # x = ordem do item no percurso em-ordem (mostra a ordenação da
        # esquerda p/ direita); o espaçamento se ajusta à largura da janela.
        largura_tela = max(c.winfo_width(), 400)
        espaco = (largura_tela - 2 * MARGEM_X) / max(1, len(itens) - 1)
        espaco = min(ESPACO_X_MAX, max(ESPACO_X_MIN, espaco))
        for i, item in enumerate(itens):
            item["x"] = MARGEM_X + i * espaco
            item["y"] = MARGEM_Y + item["nivel"] * ESPACO_Y

        largura = max(largura_tela, 2 * MARGEM_X + (len(itens) - 1) * espaco)
        nivel_max = max(item["nivel"] for item in itens)
        altura = 2 * MARGEM_Y + 20 + nivel_max * ESPACO_Y

        # Guias de nível (raiz = nível 1, como na altura da árvore)
        for nivel in range(nivel_max + 1):
            y = MARGEM_Y + nivel * ESPACO_Y
            c.create_line(MARGEM_X - 40, y, largura, y, fill="#f0f2f7")
            c.create_text(16, y, text=f"nível {nivel + 1}", anchor="w",
                          fill="#9ca3af", font=self._f(8))

        caminho = {id(n) for n in self.destaque_caminho}

        def no_destacado(item):
            return item is not None and "no" in item and id(item["no"]) in caminho

        for item in itens:  # arestas primeiro, por baixo
            pai = item["pai"]
            if pai is None:
                continue
            if "caixa" in item:
                c.create_line(pai["x"], pai["y"], item["x"], item["y"] - 12,
                              fill="#d5dae3", dash=(3, 3))
            else:
                vermelha = no_destacado(item) and no_destacado(pai)
                c.create_line(pai["x"], pai["y"], item["x"], item["y"],
                              fill=COR_CAMINHO if vermelha else "#cbd5e1",
                              width=3 if vermelha else 2)

        foco = None
        for item in itens:
            x, y = item["x"], item["y"]
            if "caixa" in item:
                retangulo_arredondado(c, x - 20, y - 12, x + 20, y + 12, 8,
                                      fill="#f3f4f6", outline="#cbd5e1")
                c.create_text(x, y, text=f"+{item['caixa']}", fill=SUAVE,
                              font=self._f(8, "bold"))
                continue

            no, jogador = item["no"], item["no"].jogador
            preenchimento, contorno = CORES_LIGA[jogador.elo]
            espessura = 2
            if jogador.nickname in self.destaque_alvo:
                halo, contorno, espessura = HALO_ALVO, COR_ALVO, 3
            elif id(no) in caminho:
                halo, contorno, espessura = HALO_CAMINHO, COR_CAMINHO, 3
            else:
                halo = None
            if self.destaque_caminho and no is self.destaque_caminho[-1]:
                foco = (x, y)

            tag = f"no{id(no)}"
            c.create_oval(x - RAIO + 2, y - RAIO + 3, x + RAIO + 2, y + RAIO + 3,
                          fill="#e5e7eb", outline="", tags=tag)  # sombra
            if halo:
                c.create_oval(x - RAIO - 7, y - RAIO - 7, x + RAIO + 7, y + RAIO + 7,
                              fill=halo, outline="", tags=tag)
            c.create_oval(x - RAIO, y - RAIO, x + RAIO, y + RAIO,
                          fill=preenchimento, outline=contorno, width=espessura, tags=tag)
            c.create_text(x, y, text=str(jogador.pontuacao), fill=TEXTO,
                          font=self._f(10, "bold"), tags=tag)
            c.create_text(x, y + RAIO + 12, text=jogador.nickname[:12], fill=SUAVE,
                          font=self._f(9), tags=tag)
            c.tag_bind(tag, "<Button-1>",
                       lambda e, nick=jogador.nickname: self._selecionar(nick))
            c.tag_bind(tag, "<Enter>", lambda e: c.configure(cursor="hand2"))
            c.tag_bind(tag, "<Leave>", lambda e: c.configure(cursor=""))

        c.configure(scrollregion=(0, 0, largura, altura))
        if foco is None:
            raiz_item = next(it for it in itens if it["pai"] is None)
            foco = (raiz_item["x"], 0)
        # Espera a janela terminar de se ajustar antes de rolar até o foco.
        self.after_idle(self._centralizar, foco[0], foco[1], largura, altura)

    def _centralizar(self, x, y, largura, altura):
        self.update_idletasks()
        vw, vh = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.xview_moveto(max(0.0, (x - vw / 2) / largura) if largura > vw else 0)
        self.canvas.yview_moveto(max(0.0, (y - vh / 2) / altura) if altura > vh else 0)

    def preencher_tabela(self, jogadores, titulo):
        self.tabela.delete(*self.tabela.get_children())
        for posicao, j in enumerate(jogadores, start=1):
            self.tabela.insert("", "end", tags=("par",) if posicao % 2 == 0 else (),
                               values=(posicao, j.nickname, j.pontuacao, j.elo,
                                       f"{j.vitorias} / {j.derrotas}"))
        self.lbl_tabela.config(text=f"{titulo}  ·  {len(jogadores)} jogador(es)")

    def _status(self, mensagem):
        """Mostra a mensagem no rodapé; 'TÍTULO: texto' ganha título em destaque."""
        titulo, separador, texto = mensagem.partition(":")
        if separador and titulo.isupper():
            self.lbl_status_titulo.config(text=titulo)
            self.lbl_status.config(text=texto.strip())
        else:
            self.lbl_status_titulo.config(text="")
            self.lbl_status.config(text=mensagem)

    def atualizar_tela(self, mensagem="", caminho=None, alvos=(),
                       tabela=None, titulo=None, abrir_tabela=False):
        """Guarda os destaques, redesenha e atualiza tabela/estatísticas."""
        self.destaque_caminho = caminho or []
        self.destaque_alvo = set(alvos)

        # Nós que precisam aparecer mesmo abaixo dos 'níveis visíveis':
        # o caminho da operação e, se forem poucos, o caminho até cada resultado.
        abertos = list(self.destaque_caminho)
        if len(self.destaque_alvo) <= MAX_ALVOS_ABERTOS:
            for nick in self.destaque_alvo:
                abertos += self._caminho(self.ranking.buscar(nick))
        self.abertos = {id(n) for n in abertos}

        n = len(self.ranking)
        self.chips["n"].config(text=str(n))
        self.chips["altura"].config(text=str(self.ranking.arvore.altura()))
        self.chips["ideal"].config(text=str(math.ceil(math.log2(n + 1)) if n else 0))

        self.update_idletasks()
        self.desenhar_arvore()
        if tabela is None:
            self.preencher_tabela(list(self.ranking.arvore.em_ordem_invertido()),
                                  "Ranking completo (maior pontuação primeiro)")
        else:
            self.preencher_tabela(tabela, titulo or "Resultado")
        self.abas.select(1 if abrir_tabela else 0)
        self._status(mensagem)

    # ============================================================ auxiliares
    def _erro(self, mensagem):
        messagebox.showwarning("Atenção", mensagem)

    def _texto(self, entrada, nome="Nickname"):
        texto = entrada.get().strip()
        if not texto:
            self._erro(f"Preencha o campo {nome}.")
            return None
        return texto

    def _inteiro(self, entrada, nome):
        try:
            valor = int(entrada.get().strip())
        except ValueError:
            self._erro(f"{nome}: digite um número inteiro.")
            return None
        if valor < 0:
            self._erro(f"{nome}: não pode ser negativo.")
            return None
        return valor

    def _caminho(self, jogador):
        return caminho_ate(self.ranking.arvore, jogador.chave) if jogador else []

    def _jogador_do_campo(self):
        nick = self._texto(self.ent_nick)
        if nick is None:
            return None
        jogador = self.ranking.buscar(nick)
        if jogador is None:
            self._erro(f"Jogador '{nick}' não encontrado.")
        return jogador

    def _selecionar(self, nick):
        jogador = self.ranking.buscar(nick)
        if jogador is None:
            return
        for entrada, valor in ((self.ent_nick, nick), (self.ent_pontos, jogador.pontuacao)):
            entrada.delete(0, "end")
            entrada.insert(0, str(valor))
        self._status(f"SELECIONADO: {jogador.nickname} — {jogador.pontuacao} pts, "
                     f"{jogador.elo}, {jogador.vitorias}V/{jogador.derrotas}D.")

    def _selecionou_linha(self, _evento):
        item = self.tabela.selection()
        if item:
            self._selecionar(str(self.tabela.item(item[0], "values")[1]))

    # =============================================================== ações
    def cadastrar(self):
        nick = self._texto(self.ent_nick)
        if nick is None:
            return
        pontos = self._inteiro(self.ent_pontos, "Pontos")
        if pontos is None:
            return
        if not self.ranking.cadastrar(nick, pontos):
            self._erro("Esse nickname já existe.")
            return
        cam = self._caminho(self.ranking.buscar(nick))
        self.atualizar_tela(
            f"INSERÇÃO: {nick} ({pontos} pts) comparou com {len(cam) - 1} nó(s) "
            f"descendo da raiz (menor → esquerda, maior → direita) e virou folha "
            f"no nível {len(cam)}. Custo O(h).", cam, [nick])

    def buscar(self):
        nick = self._texto(self.ent_nick)
        if nick is None:
            return
        jogador = self.ranking.buscar(nick)
        if jogador is None:
            self.atualizar_tela(f"BUSCA: '{nick}' não está no ranking.")
            return
        cam = self._caminho(jogador)
        self.atualizar_tela(
            f"BUSCA: {jogador.nickname} tem {jogador.pontuacao} pts ({jogador.elo}). "
            f"O dicionário nickname → pontos deu a chave em O(1) e a descida na ABB "
            f"visitou {len(cam)} nó(s), em vermelho.", cam, [nick])

    def atualizar(self):
        jogador = self._jogador_do_campo()
        if jogador is None:
            return
        pontos = self._inteiro(self.ent_pontos, "Pontos")
        if pontos is None:
            return
        antigo, nivel_antigo = jogador.pontuacao, len(self._caminho(jogador))
        self.ranking.atualizar_pontuacao(jogador.nickname, pontos)
        cam = self._caminho(jogador)
        self.atualizar_tela(
            f"ATUALIZAÇÃO: {jogador.nickname} {antigo} → {pontos} pts. O nó saiu do "
            f"nível {nivel_antigo} e foi reinserido no nível {len(cam)} — a chave "
            f"nunca é editada com o nó dentro da árvore.", cam, [jogador.nickname])

    def banir(self):
        jogador = self._jogador_do_campo()
        if jogador is None:
            return
        if not messagebox.askyesno("Banir", f"Remover {jogador.nickname} do ranking?"):
            return
        no = self._caminho(jogador)[-1]
        filhos = (no.esquerda is not None) + (no.direita is not None)
        caso = {0: "era folha (só foi desligado do pai)",
                1: "tinha 1 filho (o filho subiu para o lugar dele)",
                2: "tinha 2 filhos (foi substituído pelo sucessor em ordem)"}[filhos]
        self.ranking.remover(jogador.nickname)
        self.atualizar_tela(f"REMOÇÃO: {jogador.nickname} saiu da árvore — o nó {caso}.")

    def matchmaking(self):
        jogador = self._jogador_do_campo()
        if jogador is None:
            return
        oponente = self.ranking.oponente_proximo(jogador.nickname)
        if oponente is None:
            self.atualizar_tela("MATCHMAKING: não há outro jogador no ranking.")
            return
        self.atualizar_tela(
            f"MATCHMAKING: {jogador.nickname} × {oponente.nickname} "
            f"(diferença de {abs(jogador.pontuacao - oponente.pontuacao)} pts). "
            f"O oponente é o vizinho em ordem (predecessor ou sucessor) mais próximo — O(h).",
            self._caminho(jogador), [jogador.nickname, oponente.nickname])

    def simular(self):
        venc = self._texto(self.ent_venc, "Vencedor")
        perd = self._texto(self.ent_perd, "Perdedor") if venc else None
        if venc is None or perd is None:
            return
        try:
            resultado = self.ranking.simular_partida(venc, perd)
        except ValueError as erro:
            self._erro(str(erro))
            return
        if resultado is None:
            self._erro("Vencedor ou perdedor não encontrado.")
            return
        v, p = resultado
        self.atualizar_tela(
            f"PARTIDA: {v.nickname} agora tem {v.pontuacao} pts e {p.nickname} "
            f"{p.pontuacao} pts. Os dois foram removidos e reinseridos na ABB.",
            self._caminho(v), [v.nickname, p.nickname])

    def top_n(self):
        try:
            n = max(1, int(self.spn_n.get()))
        except ValueError:
            self._erro("Top N: digite um número inteiro.")
            return
        lista = self.ranking.top_n(n)
        self.atualizar_tela(
            f"TOP {n}: percurso em ordem invertido (direita → raiz → esquerda), "
            f"parando no {n}º — O(h + N). Os resultados (verde) ficam todos na "
            f"ponta direita da árvore. Lista completa na aba Tabela.",
            alvos=[j.nickname for j in lista], tabela=lista, titulo=f"Top {n}")

    def filtrar_liga(self):
        nome = self.cmb_liga.get()
        lista = self.ranking.liga(nome)[::-1]
        self.atualizar_tela(
            f"LIGA {nome.upper()}: busca por intervalo, que pula subárvores inteiras "
            f"fora da faixa — O(h + k). {len(lista)} jogador(es) encontrados.",
            alvos=[j.nickname for j in lista], tabela=lista,
            titulo=f"Liga {nome}", abrir_tabela=True)

    def filtrar_faixa(self):
        minimo = self._inteiro(self.ent_min, "Mínimo")
        if minimo is None:
            return
        maximo = self._inteiro(self.ent_max, "Máximo")
        if maximo is None:
            return
        if minimo > maximo:
            self._erro("O mínimo não pode ser maior que o máximo.")
            return
        lista = self.ranking.faixa(minimo, maximo)[::-1]
        self.atualizar_tela(
            f"FAIXA {minimo}–{maximo}: busca por intervalo — O(h + k). "
            f"{len(lista)} jogador(es) encontrados.",
            alvos=[j.nickname for j in lista], tabela=lista,
            titulo=f"Pontuação entre {minimo} e {maximo}", abrir_tabela=True)

    def lider_lanterna(self):
        if len(self.ranking) == 0:
            self.atualizar_tela("LÍDER E LANTERNA: o ranking está vazio.")
            return
        lider, lanterna = self.ranking.lider(), self.ranking.lanterna()
        caminho = self._caminho(lanterna) + self._caminho(lider)
        self.atualizar_tela(
            f"LÍDER E LANTERNA: o líder {lider.nickname} ({lider.pontuacao}) está "
            f"descendo sempre à direita; o lanterna {lanterna.nickname} "
            f"({lanterna.pontuacao}), sempre à esquerda. O(h).",
            caminho, [lider.nickname, lanterna.nickname])

    # ============================================================== dados
    def _novo_ranking(self, niveis):
        self.ranking = Ranking()
        self.spn_niveis.set(niveis)

    def carregar_csv(self):
        if not os.path.exists(ARQUIVO_CSV):
            self._erro("jogadores.csv não encontrado. Rode 'python gerar_dados.py'.")
            return
        self._novo_ranking(4)
        lidos, ignorados = self.ranking.carregar_csv(ARQUIVO_CSV)
        self.atualizar_tela(
            f"CSV: {lidos} jogadores carregados ({ignorados} ignorados). Mostrando só "
            f"os 4 primeiros níveis; as caixas [+N] guardam o resto. Aumente "
            f"'Níveis visíveis' para abrir mais, ou faça uma busca para abrir o caminho.")

    def exemplo_pequeno(self):
        self._novo_ranking(20)
        for nome in random.sample(NOMES, 15):
            self.ranking.cadastrar(nome, random.randint(0, 4000))
        self.atualizar_tela(
            "EXEMPLO: 15 jogadores com pontuações aleatórias — a árvore fica baixa, "
            "perto de log₂ n. Clique num nó para selecioná-lo e teste as operações.")

    def pior_caso(self):
        self._novo_ranking(20)
        for i, nome in enumerate(sorted(random.sample(NOMES, 15)), start=1):
            self.ranking.cadastrar(nome, i * 250)
        self.atualizar_tela(
            "PIOR CASO: pontuações inseridas já em ordem crescente. Cada nó vira "
            "filho direito do anterior e a ABB vira uma lista (altura = n = 15, "
            "ideal = 4). Por isso existem árvores balanceadas (AVL, Rubro-Negra).")

    def limpar(self):
        self._novo_ranking(20)
        self.atualizar_tela("VAZIO: ranking sem jogadores. Use \"Inserir\" para começar.")


if __name__ == "__main__":
    App().mainloop()
