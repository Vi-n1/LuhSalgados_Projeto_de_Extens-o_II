from datetime import date
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import pandas as pd


class MainView:
    def __init__(self, root: tk.Tk, categorias: list[str]):
        self.root = root
        self.root.title("LuhSalgados — Controle de Entradas, Saídas e Previsão")
        self.root.geometry("1120x720")
        self.categorias = categorias
        self._build_ui()

    def _build_ui(self):
        top_frame = ttk.LabelFrame(self.root, text="Resumo Geral, Meta e Exportação", padding=10)
        top_frame.pack(fill="x", padx=10, pady=(10, 5))

        self.lbl_entradas = ttk.Label(top_frame, text="Entradas: R$ 0,00", font=("Segoe UI", 10, "bold"))
        self.lbl_entradas.grid(row=0, column=0, padx=8, sticky="w")

        self.lbl_saidas = ttk.Label(top_frame, text="Saídas: R$ 0,00", font=("Segoe UI", 10, "bold"))
        self.lbl_saidas.grid(row=0, column=1, padx=8, sticky="w")

        self.lbl_saldo = ttk.Label(top_frame, text="Saldo / Lucro Líquido: R$ 0,00", font=("Segoe UI", 10, "bold"))
        self.lbl_saldo.grid(row=0, column=2, padx=8, sticky="w")

        ttk.Label(top_frame, text="Meta (R$):").grid(row=0, column=3, padx=(14, 4), sticky="e")
        self.entry_meta = ttk.Entry(top_frame, width=11)
        self.entry_meta.grid(row=0, column=4, padx=4)

        self.btn_salvar_meta = ttk.Button(top_frame, text="Salvar Meta")
        self.btn_salvar_meta.grid(row=0, column=5, padx=4)

        self.btn_exemplo = ttk.Button(top_frame, text="Dados Exemplo")
        self.btn_exemplo.grid(row=0, column=6, padx=4)

        self.btn_export_csv = ttk.Button(top_frame, text="Exportar CSV")
        self.btn_export_csv.grid(row=0, column=7, padx=4)

        self.btn_export_xlsx = ttk.Button(top_frame, text="Exportar Excel")
        self.btn_export_xlsx.grid(row=0, column=8, padx=4)

        self.lbl_progresso_meta = ttk.Label(top_frame, text="Progresso da meta: 0.0%")
        self.lbl_progresso_meta.grid(row=1, column=0, columnspan=9, padx=8, pady=(6, 0), sticky="w")

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=5)

        self.tab_lancamentos = ttk.Frame(notebook, padding=10)
        self.tab_ml = ttk.Frame(notebook, padding=10)

        notebook.add(self.tab_lancamentos, text="Lançamentos (Entradas e Saídas)")
        notebook.add(self.tab_ml, text="Previsão de Metas e Fluxo (ML Básico)")

        self._build_tab_lancamentos()
        self._build_tab_ml()

    def _build_tab_lancamentos(self):
        form = ttk.LabelFrame(self.tab_lancamentos, text="Novo Lançamento", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Data (AAAA-MM-DD):").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        self.entry_data = ttk.Entry(form, width=14)
        self.entry_data.insert(0, date.today().isoformat())
        self.entry_data.grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(form, text="Tipo:").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        self.combo_tipo = ttk.Combobox(form, values=["Entrada", "Saida"], state="readonly", width=12)
        self.combo_tipo.set("Entrada")
        self.combo_tipo.grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(form, text="Categoria:").grid(row=0, column=4, padx=4, pady=4, sticky="w")
        self.combo_cat = ttk.Combobox(form, values=self.categorias, width=28)
        self.combo_cat.set(self.categorias[0])
        self.combo_cat.grid(row=0, column=5, padx=4, pady=4)

        ttk.Label(form, text="Valor (R$):").grid(row=1, column=0, padx=4, pady=4, sticky="w")
        self.entry_valor = ttk.Entry(form, width=14)
        self.entry_valor.grid(row=1, column=1, padx=4, pady=4)

        ttk.Label(form, text="Descrição:").grid(row=1, column=2, padx=4, pady=4, sticky="w")
        self.entry_desc = ttk.Entry(form, width=44)
        self.entry_desc.grid(row=1, column=3, columnspan=3, padx=4, pady=4, sticky="we")

        self.btn_adicionar = ttk.Button(form, text="Adicionar Lançamento")
        self.btn_adicionar.grid(row=1, column=6, padx=8, pady=4)

        self.btn_excluir = ttk.Button(form, text="Excluir Selecionado")
        self.btn_excluir.grid(row=0, column=6, padx=8, pady=4)

        cols = ("id", "data", "tipo", "categoria", "descricao", "valor")
        self.tree = ttk.Treeview(self.tab_lancamentos, columns=cols, show="headings", height=18)
        headings = {
            "id": "ID",
            "data": "Data",
            "tipo": "Tipo",
            "categoria": "Categoria",
            "descricao": "Descrição",
            "valor": "Valor (R$)",
        }
        widths = {"id": 50, "data": 110, "tipo": 90, "categoria": 230, "descricao": 380, "valor": 110}
        for c in cols:
            self.tree.heading(c, text=headings[c])
            self.tree.column(c, width=widths[c], anchor="e" if c == "valor" else "w")

        self.tree.pack(fill="both", expand=True, pady=(10, 0))

    def _build_tab_ml(self):
        info_frame = ttk.LabelFrame(self.tab_ml, text="Modelo Preditivo (Regressão Linear Mensal)", padding=10)
        info_frame.pack(fill="x")

        self.lbl_previsao = ttk.Label(
            info_frame,
            text="Adicione lançamentos em pelo menos 2 meses diferentes para gerar previsão.",
            font=("Segoe UI", 10),
            wraplength=1040,
            justify="left",
        )
        self.lbl_previsao.pack(anchor="w")

        chart_frame = ttk.Frame(self.tab_ml)
        chart_frame.pack(fill="both", expand=True, pady=(10, 0))

        self.fig = Figure(figsize=(9, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def bind_events(self, controller):
        self.btn_salvar_meta.config(command=controller.on_salvar_meta)
        self.btn_exemplo.config(command=controller.on_inserir_exemplo)
        self.btn_export_csv.config(command=controller.on_exportar_csv)
        self.btn_export_xlsx.config(command=controller.on_exportar_excel)
        self.btn_adicionar.config(command=controller.on_adicionar_lancamento)
        self.btn_excluir.config(command=controller.on_excluir_lancamento)

    def limpar_campos_lancamento(self):
        self.entry_valor.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)

    def get_dados_formulario_lancamento(self) -> dict:
        return {
            "data": self.entry_data.get().strip(),
            "tipo": self.combo_tipo.get().strip(),
            "categoria": self.combo_cat.get().strip(),
            "descricao": self.entry_desc.get().strip(),
            "valor": self.entry_valor.get().strip(),
        }

    def get_valor_meta_input(self) -> str:
        return self.entry_meta.get().strip()

    def get_id_selecionado(self):
        sel = self.tree.selection()
        if not sel:
            return None
        return self.tree.item(sel[0])["values"][0]

    def render_resumo_e_meta(self, resumo: dict, meta_val: float, progresso: dict):
        self.lbl_entradas.config(text=f"Entradas: R$ {resumo['entradas']:,.2f}")
        self.lbl_saidas.config(text=f"Saídas: R$ {resumo['saidas']:,.2f}")
        self.lbl_saldo.config(text=f"Saldo / Lucro Líquido: R$ {resumo['saldo']:,.2f}")

        if self.root.focus_get() != self.entry_meta:
            self.entry_meta.delete(0, tk.END)
            self.entry_meta.insert(0, f"{meta_val:.2f}")

        self.lbl_progresso_meta.config(
            text=(
                f"Progresso da meta (R$ {meta_val:,.2f}): {progresso['percentual']:.1f}% atingido | "
                f"Falta: R$ {progresso['falta']:,.2f}"
            )
        )

    def render_tabela(self, df: pd.DataFrame):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for _, r in df.iterrows():
            self.tree.insert(
                "",
                "end",
                values=(r["id"], r["data"], r["tipo"], r["categoria"], r["descricao"] or "", f"{r['valor']:.2f}"),
            )

    def render_previsao_e_grafico(self, mensal: pd.DataFrame, previsao: dict):
        self.ax.clear()
        self.lbl_previsao.config(text=previsao["mensagem"])

        if not mensal.empty:
            meses = mensal.index.tolist()
            self.ax.plot(meses, mensal["Entrada"], marker="o", label="Entradas (R$)")
            self.ax.plot(meses, mensal["Saida"], marker="s", label="Saídas (R$)")
            self.ax.plot(meses, mensal["Lucro"], marker="^", label="Lucro Líquido (R$)")

            if previsao.get("status") == "ok":
                self.ax.scatter(
                    [previsao["prox_rotulo"]],
                    [previsao["prev_lucro"]],
                    marker="*",
                    s=140,
                    label="Prev. Lucro Próx. Período",
                )

            self.ax.set_ylabel("Valor (R$)")
            self.ax.grid(True, linestyle="--", alpha=0.4)
            self.ax.legend()

        self.ax.set_title("Evolução Mensal e Previsão")
        self.fig.tight_layout()
        self.canvas.draw()