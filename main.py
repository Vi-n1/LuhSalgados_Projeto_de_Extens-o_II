import tkinter as tk

from src.controller.app_controller import AppController
from src.database import init_db
from src.models.lancamento_model import LancamentoModel
from src.models.meta_model import MetaModel
from src.views.main_view import MainView


def main():
    init_db()
    root = tk.Tk()

    lancamento_model = LancamentoModel()
    meta_model = MetaModel()
    view = MainView(root, categorias=LancamentoModel.CATEGORIAS_PADRAO)

    AppController(
        lancamento_model=lancamento_model,
        meta_model=meta_model,
        view=view,
    )
    root.mainloop()


if __name__ == "__main__":
    main()