from pathlib import Path
import pandas as pd


def _resolver_coluna(df: pd.DataFrame, candidatos: list[str]) -> str | None:
    mapa = {col.strip().lower(): col for col in df.columns}
    for nome in candidatos:
        chave = nome.strip().lower()
        if chave in mapa:
            return mapa[chave]
    return None


def preparar_dados(input_csv: str, output_csv: str) -> pd.DataFrame:
    df = pd.read_csv(input_csv)

    # 1. Converter datas
    col_data = _resolver_coluna(df, ["data", "data_pedido", "order_date", "date"])
    if col_data:
        df[col_data] = pd.to_datetime(df[col_data], errors="coerce")

    # 2. Padronizar status
    col_status = _resolver_coluna(df, ["status", "estado", "order_status"])
    if col_status:
        df[col_status] = df[col_status].astype(str).str.strip().str.lower()

    # 3. Remover duplicados
    col_pedido = _resolver_coluna(df, ["pedido_id", "id_pedido", "order_id", "id"])
    if col_pedido:
        df = df.drop_duplicates(subset=[col_pedido])
    else:
        df = df.drop_duplicates()

    # 4. Criar / normalizar coluna de receita
    col_receita = _resolver_coluna(df, ["receita", "valor_total", "total", "revenue"])
    col_qtd = _resolver_coluna(df, ["quantidade", "qtd", "quantity"])
    col_preco = _resolver_coluna(df, ["preco_unitario", "valor_unitario", "preco", "unit_price"])

    if col_receita:
        df["receita"] = pd.to_numeric(
            df[col_receita].astype(str).str.replace(",", ".", regex=False),
            errors="coerce",
        ).fillna(0.0)
    elif col_qtd and col_preco:
        qtd = pd.to_numeric(df[col_qtd].astype(str).str.replace(",", ".", regex=False), errors="coerce").fillna(0.0)
        preco = pd.to_numeric(df[col_preco].astype(str).str.replace(",", ".", regex=False), errors="coerce").fillna(0.0)
        df["receita"] = qtd * preco
    else:
        df["receita"] = 0.0

    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, sep=";", decimal=",", index=False)
    return carregar_dados_limpos(output_csv)


def carregar_dados_limpos(clean_csv: str) -> pd.DataFrame:
    return pd.read_csv(clean_csv, sep=";", decimal=",")
