import json
import pandas as pd
import metrics


TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "obter_receita_total",
            "description": "Retorna a receita total de pedidos concluídos no dataset filtrado.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_total_pedidos",
            "description": "Retorna o número de pedidos concluídos únicos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_ticket_medio",
            "description": "Retorna o ticket médio (receita total / total de pedidos concluídos).",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_clientes_unicos",
            "description": "Retorna o número de clientes únicos em pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_receita_media_por_cliente",
            "description": "Retorna a receita média por cliente único em pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "obter_taxa_cancelamento",
            "description": "Retorna a taxa de cancelamento em percentagem.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
]


def executar_ferramenta(nome: str, argumentos_json: str | None, df: pd.DataFrame) -> str:
    _ = argumentos_json
    funcoes = {
        "obter_receita_total": metrics.obter_receita_total,
        "obter_total_pedidos": metrics.obter_total_pedidos,
        "obter_ticket_medio": metrics.obter_ticket_medio,
        "obter_clientes_unicos": metrics.obter_clientes_unicos,
        "obter_receita_media_por_cliente": metrics.obter_receita_media_por_cliente,
        "obter_taxa_cancelamento": metrics.obter_taxa_cancelamento,
    }
    fn = funcoes.get(nome)
    if not fn:
        return json.dumps({"erro": f"Ferramenta desconhecida: {nome}"})
    resultado = fn(df)
    return json.dumps({"ferramenta": nome, "resultado": resultado}, ensure_ascii=False)
