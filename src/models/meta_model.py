from src.database import get_connection


class MetaModel:
    def obter_valor_meta(self) -> float:
        with get_connection() as conn:
            row = conn.execute("SELECT valor_meta FROM meta_financeira WHERE id = 1").fetchone()
            return float(row[0]) if row else 3000.0

    def atualizar_valor_meta(self, valor_meta: float) -> None:
        if valor_meta <= 0:
            raise ValueError("O valor da meta deve ser maior que zero.")
        with get_connection() as conn:
            conn.execute("UPDATE meta_financeira SET valor_meta = ? WHERE id = 1", (valor_meta,))
            conn.commit()

    def calcular_progresso(self, saldo_atual: float, valor_meta: float) -> dict:
        pct = (saldo_atual / valor_meta * 100.0) if valor_meta > 0 else 0.0
        falta = max(0.0, valor_meta - saldo_atual)
        return {"percentual": pct, "falta": falta, "atingida": falta == 0.0}