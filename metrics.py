import pandas as pd


def _col(df: pd.DataFrame, candidatos: list[str]) -> str:
    mapa = {c.strip().lower(): c for c in df.columns}
    for cand in candidatos:
        if cand.lower() in mapa:
            return mapa[cand.lower()]
    raise KeyError(f"Nenhuma coluna encontrada entre: {candidatos}")


def _concluidos(df: pd.DataFrame) -> pd.DataFrame:
    col_status = _col(df, ["status", "estado", "order_status"])
    status_norm = df[col_status].astype(str).str.strip().str.lower()
    mask = status_norm.isin(["concluido", "concluído", "completed", "paid", "entregue"])
    return df[mask] if mask.any() else df


def obter_receita_total(df: pd.DataFrame) -> float:
    col_rec = _col(df, ["receita", "total", "valor_total", "revenue"])
    base = _concluidos(df)
    return float(pd.to_numeric(base[col_rec], errors="coerce").fillna(0.0).sum())


def obter_total_pedidos(df: pd.DataFrame) -> int:
    col_id = _col(df, ["pedido_id", "id_pedido", "order_id", "id"])
    return int(_concluidos(df)[col_id].nunique())


def obter_ticket_medio(df: pd.DataFrame) -> float:
    pedidos = obter_total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return float(obter_receita_total(df) / pedidos)


def obter_clientes_unicos(df: pd.DataFrame) -> int:
    col_cli = _col(df, ["cliente_id", "id_cliente", "customer_id", "cliente"])
    return int(_concluidos(df)[col_cli].nunique())


def obter_receita_media_por_cliente(df: pd.DataFrame) -> float:
    clientes = obter_clientes_unicos(df)
    if clientes == 0:
        return 0.0
    return float(obter_receita_total(df) / clientes)


def obter_taxa_cancelamento(df: pd.DataFrame) -> float:
    col_id = _col(df, ["pedido_id", "id_pedido", "order_id", "id"])
    col_status = _col(df, ["status", "estado", "order_status"])
    total = df[col_id].nunique()
    if total == 0:
        return 0.0
    status_norm = df[col_status].astype(str).str.strip().str.lower()
    cancelados = df[status_norm.isin(["cancelado", "cancelled", "canceled"])][col_id].nunique()
    return float((cancelados / total) * 100.0)
