from pathlib import Path
import pandas as pd


def preparar_dados(input_csv: str, output_csv: str) -> pd.DataFrame:
    df = pd.read_csv(input_csv)

    # 1. Converter datas
    # 2. Padronizar status (ex.: strip/lower)
    # 3. Remover duplicados
    # 4. Criar coluna de receita

    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, sep=";", decimal=",", index=False)
    return carregar_dados_limpos(output_csv)


def carregar_dados_limpos(clean_csv: str) -> pd.DataFrame:
return pd.read_csv(clean_csv, sep=";", decimal=",")
