import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from src.database import get_connection


class LancamentoModel:
    CATEGORIAS_PADRAO = [
        "Encomenda Salgados",
        "Taxa de Entrega",
        "Farinha e Massas",
        "Recheios (Frango/Carne/Queijo)",
        "Óleo e Fritura",
        "Embalagens",
        "Gás e Energia",
        "Outros",
    ]

    def listar_df(self) -> pd.DataFrame:
        with get_connection() as conn:
            return pd.read_sql_query("SELECT * FROM lancamentos ORDER BY data DESC, id DESC", conn)

    def adicionar(self, data_str: str, tipo: str, categoria: str, descricao: str, valor: float) -> None:
        if tipo not in ("Entrada", "Saida"):
            raise ValueError("Tipo inválido. Use 'Entrada' ou 'Saida'.")
        if valor <= 0:
            raise ValueError("O valor deve ser maior que zero.")
        pd.to_datetime(data_str, format="%Y-%m-%d")

        with get_connection() as conn:
            conn.execute(
                "INSERT INTO lancamentos (data, tipo, categoria, descricao, valor) VALUES (?, ?, ?, ?, ?)",
                (data_str, tipo, categoria or "Geral", descricao, valor),
            )
            conn.commit()

    def excluir(self, lancamento_id: int) -> None:
        with get_connection() as conn:
            conn.execute("DELETE FROM lancamentos WHERE id = ?", (lancamento_id,))
            conn.commit()

    def inserir_dados_exemplo(self) -> None:
        exemplos = [
            ("2026-07-10", "Entrada", "Encomenda Salgados", "300 coxinha e risole festa", 420.0),
            ("2026-07-08", "Saida", "Farinha e Massas", "Saco farinha e temperos", 95.0),
            ("2026-07-09", "Saida", "Recheios (Frango/Carne/Queijo)", "Frango, queijo e presunto", 140.0),
            ("2026-08-15", "Entrada", "Encomenda Salgados", "450 salgados variados", 630.0),
            ("2026-08-12", "Saida", "Recheios (Frango/Carne/Queijo)", "Insumos recheio", 190.0),
            ("2026-08-14", "Saida", "Óleo e Fritura", "Óleo e embalagens", 85.0),
            ("2026-09-20", "Entrada", "Encomenda Salgados", "600 salgados encomenda evento", 840.0),
            ("2026-09-18", "Saida", "Recheios (Frango/Carne/Queijo)", "Insumos recheio", 240.0),
            ("2026-09-19", "Saida", "Embalagens", "Caixas e forminhas", 70.0),
            ("2026-10-18", "Entrada", "Encomenda Salgados", "700 salgados encomenda", 980.0),
            ("2026-10-15", "Saida", "Recheios (Frango/Carne/Queijo)", "Insumos recheio", 270.0),
            ("2026-10-16", "Saida", "Gás e Energia", "Botijão de gás", 115.0),
        ]
        with get_connection() as conn:
            conn.executemany(
                "INSERT INTO lancamentos (data, tipo, categoria, descricao, valor) VALUES (?, ?, ?, ?, ?)",
                exemplos,
            )
            conn.commit()

    def calcular_resumo(self, df: pd.DataFrame) -> dict:
        entradas = float(df[df["tipo"] == "Entrada"]["valor"].sum()) if not df.empty else 0.0
        saidas = float(df[df["tipo"] == "Saida"]["valor"].sum()) if not df.empty else 0.0
        saldo = entradas - saidas
        return {"entradas": entradas, "saidas": saidas, "saldo": saldo}

    def serie_mensal(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame(columns=["Entrada", "Saida", "Lucro"])

        temp = df.copy()
        temp["mes"] = pd.to_datetime(temp["data"]).dt.to_period("M").astype(str)
        mensal = (
            temp.pivot_table(index="mes", columns="tipo", values="valor", aggfunc="sum", fill_value=0.0)
            .sort_index()
        )
        if "Entrada" not in mensal.columns:
            mensal["Entrada"] = 0.0
        if "Saida" not in mensal.columns:
            mensal["Saida"] = 0.0
        mensal["Lucro"] = mensal["Entrada"] - mensal["Saida"]
        return mensal

    def prever_proximo_mes(self, mensal: pd.DataFrame, saldo_atual: float, valor_meta: float) -> dict:
        if mensal.empty:
            return {
                "status": "sem_dados",
                "mensagem": "Sem dados ainda. Clique em 'Dados Exemplo' ou cadastre lançamentos.",
            }

        meses = mensal.index.tolist()
        if len(meses) < 2:
            return {
                "status": "poucos_meses",
                "mensagem": "Há apenas 1 mês de dados. Cadastre lançamentos em pelo menos 2 meses para treinar a regressão linear.",
            }

        x = np.arange(len(meses)).reshape(-1, 1)
        prox_x = np.array([[len(meses)]])

        prev_ent = float(LinearRegression().fit(x, mensal["Entrada"].values).predict(prox_x)[0])
        prev_sai = float(LinearRegression().fit(x, mensal["Saida"].values).predict(prox_x)[0])
        prev_luc = float(LinearRegression().fit(x, mensal["Lucro"].values).predict(prox_x)[0])

        falta_meta = max(0.0, valor_meta - saldo_atual)
        if falta_meta == 0:
            msg_meta = "Meta já atingida com o saldo acumulado atual!"
        elif prev_luc > 0:
            meses_estimados = falta_meta / prev_luc
            msg_meta = (
                f"Estimativa para atingir a meta de R$ {valor_meta:,.2f}: "
                f"~{meses_estimados:.1f} período(s) no ritmo previsto."
            )
        else:
            msg_meta = "Lucro mensal previsto não está positivo no momento; revise custos/preços para acelerar a meta."

        prox_rotulo = f"Prev({len(meses) + 1})"
        mensagem = (
            f"Próximo período ({prox_rotulo}) — Entradas previstas: R$ {prev_ent:,.2f} | "
            f"Saídas previstas: R$ {prev_sai:,.2f} | Lucro líquido previsto: R$ {prev_luc:,.2f}\n"
            f"{msg_meta}"
        )

        return {
            "status": "ok",
            "prox_rotulo": prox_rotulo,
            "prev_entradas": prev_ent,
            "prev_saidas": prev_sai,
            "prev_lucro": prev_luc,
            "mensagem": mensagem,
        }

    def exportar_csv(self, caminho_arquivo: str, df: pd.DataFrame) -> None:
        df.to_csv(caminho_arquivo, index=False, encoding="utf-8-sig", sep=";")

    def exportar_excel(self, caminho_arquivo: str, df: pd.DataFrame, mensal: pd.DataFrame) -> None:
        with pd.ExcelWriter(caminho_arquivo, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Lancamentos", index=False)
            mensal_export = mensal.reset_index().rename(columns={"mes": "Mes"})
            mensal_export.to_excel(writer, sheet_name="Resumo_Mensal", index=False)