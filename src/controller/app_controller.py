from tkinter import filedialog, messagebox

from src.models.lancamento_model import LancamentoModel
from src.models.meta_model import MetaModel
from src.views.main_view import MainView


class AppController:
    def __init__(self, lancamento_model: LancamentoModel, meta_model: MetaModel, view: MainView):
        self.lancamento_model = lancamento_model
        self.meta_model = meta_model
        self.view = view
        self.view.bind_events(self)
        self.atualizar_tela()

    def atualizar_tela(self):
        df = self.lancamento_model.listar_df()
        resumo = self.lancamento_model.calcular_resumo(df)
        mensal = self.lancamento_model.serie_mensal(df)

        meta_val = self.meta_model.obter_valor_meta()
        progresso = self.meta_model.calcular_progresso(resumo["saldo"], meta_val)
        previsao = self.lancamento_model.prever_proximo_mes(mensal, resumo["saldo"], meta_val)

        self.view.render_resumo_e_meta(resumo, meta_val, progresso)
        self.view.render_tabela(df)
        self.view.render_previsao_e_grafico(mensal, previsao)

    def on_adicionar_lancamento(self):
        dados = self.view.get_dados_formulario_lancamento()
        try:
            valor = float(dados["valor"].replace(",", "."))
            self.lancamento_model.adicionar(
                data_str=dados["data"],
                tipo=dados["tipo"],
                categoria=dados["categoria"],
                descricao=dados["descricao"],
                valor=valor,
            )
        except Exception:
            messagebox.showwarning("Atenção", "Informe uma data válida (AAAA-MM-DD) e um valor maior que zero.")
            return

        self.view.limpar_campos_lancamento()
        self.atualizar_tela()

    def on_excluir_lancamento(self):
        lancamento_id = self.view.get_id_selecionado()
        if lancamento_id is None:
            messagebox.showinfo("Aviso", "Selecione um lançamento na tabela para excluir.")
            return
        self.lancamento_model.excluir(int(lancamento_id))
        self.atualizar_tela()

    def on_salvar_meta(self):
        raw_meta = self.view.get_valor_meta_input()
        try:
            valor_meta = float(raw_meta.replace(",", "."))
            self.meta_model.atualizar_valor_meta(valor_meta)
        except Exception:
            messagebox.showwarning("Atenção", "Digite um valor de meta válido (maior que zero).")
            return
        self.atualizar_tela()

    def on_inserir_exemplo(self):
        self.lancamento_model.inserir_dados_exemplo()
        self.atualizar_tela()

    def on_exportar_csv(self):
        df = self.lancamento_model.listar_df()
        if df.empty:
            messagebox.showinfo("Aviso", "Não há lançamentos para exportar.")
            return

        caminho = filedialog.asksaveasfilename(
            title="Salvar lançamentos em CSV",
            defaultextension=".csv",
            initialfile="lancamentos_luhsalgados.csv",
            filetypes=[("Arquivos CSV", "*.csv")],
        )
        if not caminho:
            return

        try:
            self.lancamento_model.exportar_csv(caminho, df)
            messagebox.showinfo("Sucesso", "Dados exportados para CSV com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao exportar CSV: {e}")

    def on_exportar_excel(self):
        df = self.lancamento_model.listar_df()
        if df.empty:
            messagebox.showinfo("Aviso", "Não há lançamentos para exportar.")
            return

        caminho = filedialog.asksaveasfilename(
            title="Salvar relatório em Excel",
            defaultextension=".xlsx",
            initialfile="relatorio_luhsalgados.xlsx",
            filetypes=[("Planilhas Excel", "*.xlsx")],
        )
        if not caminho:
            return

        try:
            mensal = self.lancamento_model.serie_mensal(df)
            self.lancamento_model.exportar_excel(caminho, df, mensal)
            messagebox.showinfo("Sucesso", "Relatório exportado para Excel (.xlsx) com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao exportar Excel: {e}")