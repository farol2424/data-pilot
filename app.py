import os
from pathlib import Path
import pandas as pd
import plotly.express as px
import requests
import streamlit as st
from dotenv import load_dotenv

import data_prep
import llm_tools
import metrics

load_dotenv()

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot — Painel de Vendas & Agente")

RAW_CSV = Path("data/sales.csv")
CLEAN_CSV = Path("data/sales_clean.csv")


@st.cache_data
def carregar_base() -> pd.DataFrame:
    if CLEAN_CSV.exists():
        return data_prep.carregar_dados_limpos(str(CLEAN_CSV))
    if RAW_CSV.exists():
        return data_prep.preparar_dados(str(RAW_CSV), str(CLEAN_CSV))
    st.warning("Coloque o arquivo `data/sales.csv` para carregar os dados reais. Usando amostra temporária.")
    return pd.DataFrame(
        {
            "pedido_id": [1, 2, 3, 4],
            "cliente_id": ["C1", "C2", "C1", "C3"],
            "categoria": ["Eletrônicos", "Casa", "Eletrônicos", "Moda"],
            "status": ["concluido", "concluido", "cancelado", "concluido"],
            "data": pd.to_datetime(["2026-01-10", "2026-01-18", "2026-02-05", "2026-02-20"]),
            "receita": [1200.0, 450.0, 300.0, 800.0],
        }
    )


df = carregar_base()

menu = st.sidebar.radio("Navegação", ["Painel", "Chat com IA"])

categorias = ["Todas"]
col_cat = next((c for c in df.columns if c.strip().lower() in ["categoria", "category"]), None)
if col_cat:
    categorias += sorted(df[col_cat].dropna().astype(str).unique().tolist())
    cat_selecionada = st.sidebar.selectbox("Categoria", categorias)
    df_filtrado = df if cat_selecionada == "Todas" else df[df[col_cat].astype(str) == cat_selecionada]
else:
    df_filtrado = df

if menu == "Painel":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Receita Total", f"R$ {metrics.obter_receita_total(df_filtrado):,.2f}")
    c2.metric("Pedidos Concluídos", metrics.obter_total_pedidos(df_filtrado))
    c3.metric("Ticket Médio", f"R$ {metrics.obter_ticket_medio(df_filtrado):,.2f}")
    c4.metric("Receita / Cliente", f"R$ {metrics.obter_receita_media_por_cliente(df_filtrado):,.2f}")

    col_data = next((c for c in df_filtrado.columns if c.strip().lower() in ["data", "data_pedido", "order_date", "date"]), None)
    if col_data:
        temp = df_filtrado.copy()
        temp["mes"] = pd.to_datetime(temp[col_data], errors="coerce").dt.to_period("M").astype(str)
        serie = temp.groupby("mes", as_index=False)["receita"].sum().sort_values("mes")
        fig = px.bar(serie, x="mes", y="receita", title="Receita Mensal")
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(df_filtrado, use_container_width=True)

else:
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip()

    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    pergunta = st.chat_input("Pergunte sobre receita, pedidos, ticket médio, clientes ou cancelamento...")
    if pergunta:
        st.session_state.mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)

        if not api_key:
            resposta = "Configure `OPENROUTER_API_KEY` no arquivo `.env` para usar o chat."
        else:
            messages = [
                {
                    "role": "system",
                    "content": "Responda em português usando obrigatoriamente as ferramentas disponíveis para calcular métricas.",
                },
                *[{"role": m["role"], "content": m["content"]} for m in st.session_state.mensagens],
            ]
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": model,
                "messages": messages,
                "tools": llm_tools.TOOLS_SCHEMA,
                "tool_choice": "auto",
            }
            resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            message = data["choices"][0]["message"]

            if message.get("tool_calls"):
                messages.append(message)
                for tc in message["tool_calls"]:
                    nome = tc["function"]["name"]
                    args = tc["function"].get("arguments")
                    resultado = llm_tools.executar_ferramenta(nome, args, df_filtrado)
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc["id"],
                            "content": resultado,
                        }
                    )
                payload["messages"] = messages
                resp2 = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=60)
                resp2.raise_for_status()
                resposta = resp2.json()["choices"][0]["message"].get("content", "")
            else:
                resposta = message.get("content", "")

        st.session_state.mensagens.append({"role": "assistant", "content": resposta})
        with st.chat_message("assistant"):
            st.markdown(resposta)
