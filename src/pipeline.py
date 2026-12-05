import logging
import polars as pl
from sqlalchemy import Engine

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def read_table(engine: Engine, table_name: str) -> pl.DataFrame:
    logging.info(f"Lendo tabela {table_name}...")
    query = f"SELECT * FROM {table_name}"
    df = pl.read_database(query=query, connection=engine.connect())
    logging.info(f"Dados lidos: {df.shape[0]} linhas, {df.shape[1]} colunas")
    return df

def transform_data(df: pl.DataFrame) -> pl.DataFrame:
    logging.info("Aplicando transformações...")
    
    if "valor_unitario" in df.columns and "quantidade" in df.columns:
        df_processed = df.with_columns(
            (pl.col("valor_unitario") * pl.col("quantidade")).alias("valor_total")
        ).filter(
            pl.col("valor_total").is_not_null()
        )
    else:
        logging.warning("Colunas necessárias não encontradas. Retornando original.")
        df_processed = df
        
    logging.info(f"Transformação concluída. Shape final: {df_processed.shape}")
    return df_processed