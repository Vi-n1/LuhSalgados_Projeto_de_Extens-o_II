# 🥟 LuhSalgados — Gestão Financeira & Previsão de Metas (ML)

Aplicação desktop em **Python** desenvolvida para o componente **Projeto de Extensão II – CST em Ciência de Dados**. O sistema ajuda a organizar as finanças de um microempreendimento caseiro de salgados por encomenda, reunindo controle de fluxo de caixa, metas financeiras, exportação de planilhas e previsão com Aprendizado de Máquina.

---

## ✨ Funcionalidades

- **Controle de Entradas e Saídas:** Registro e exclusão de lançamentos (encomendas, entregas, insumos, embalagens, gás e energia) com cálculo de saldo/lucro líquido.
- **Metas Financeiras:** Definição de meta (ex.: equipamentos ou reserva) com acompanhamento de percentual atingido e valor restante.
- **Previsão com Machine Learning:** Série mensal com **Regressão Linear** (`scikit-learn`) e gráficos (`matplotlib`) para projetar receitas, despesas, lucro líquido e estimativa de prazo para a meta.
- **Exportação de Dados:** Exportação dos registros e do resumo mensal para **CSV** e **Excel (`.xlsx`)**.

---

## 🏗️ Arquitetura do Projeto (MVC)

```text
LuhSalgados/
├── src/
│   ├── controller/
│   │   ├── __init__.py
│   │   └── app_controller.py      # Conecta View e Models, valida entradas e coordena ações
│   ├── models/
│   │   ├── __init__.py
│   │   ├── lancamento_model.py    # Lançamentos, cálculo mensal, exportação e Regressão Linear
│   │   └── meta_model.py          # Persistência e cálculo de progresso da meta
│   ├── views/
│   │   ├── __init__.py
│   │   └── main_view.py           # Interface gráfica em Tkinter e gráficos Matplotlib
│   ├── __init__.py
│   └── database.py                # Conexão e inicialização do banco SQLite local
├── main.py                        # Ponto de entrada da aplicação
└── requirements.txt               # Dependências Python do projeto
```

---

## 🛠️ Tecnologias Utilizadas

- **Python 3** e **Tkinter** — Interface gráfica desktop
- **SQLite3** — Banco de dados relacional local
- **Pandas** e **NumPy** — Manipulação de dados e séries temporais mensais
- **Scikit-Learn** — Modelo preditivo de Regressão Linear
- **Matplotlib** — Geração de gráficos na interface
- **OpenPyXL** — Exportação de relatórios para Excel (`.xlsx`)

---

## 🚀 Como Rodar o Projeto

1. **Clone o repositório e acesse a pasta:**
   ```bash
   git clone https://github.com/Vi-n1/LuhSalgados_Projeto_de_Extens-o_II.git
   cd LuhSalgados
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Execute a aplicação:**
   ```bash
   python main.py
   ```

---

## 📌 Contexto Acadêmico

Projeto desenvolvido por **Venicius Santana Lima** — CST em Ciência de Dados (Petrolina – PE, 2026), alinhado às metas **ODS 8.3**, **ODS 12.5** e **ODS 1.4** da ONU.
