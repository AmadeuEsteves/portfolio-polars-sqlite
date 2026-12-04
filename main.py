import importlib

try:
    pl = importlib.import_module("polars")
except ModuleNotFoundError as exc:
    if exc.name == "polars":
        raise ModuleNotFoundError(
            "Dependência 'polars' não encontrada. Instale-a com: python -m pip install polars"
        ) from exc
    raise
try:
    sqlalchemy = importlib.import_module("sqlalchemy")
except ModuleNotFoundError as exc:
    if exc.name == "sqlalchemy":
        raise ModuleNotFoundError(
            "Dependência 'sqlalchemy' não encontrada. Instale-a com: python -m pip install sqlalchemy"
        ) from exc
    raise
create_engine = sqlalchemy.create_engine
import logging

# Configuração de logging para debug
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Configuração do Banco de Dados
DB_PATH = "large_data.db"
TABLE_SOURCE = "vendas_raw"
TABLE_TARGET = "vendas_processed"

def create_engine_sqlite(path: str):
    """Cria a engine do SQLAlchemy para o SQLite."""
    return create_engine(f"sqlite:///{path}")

def read_large_table(engine):
    """
    Lê a tabela de origem.
    Nota: Para milhões de registros, o ideal seria usar iter_batches,
    mas para o setup inicial, vamos ler e mostrar o shape.
    """
    logging.info(f"Lendo tabela {TABLE_SOURCE}...")
    query = f"SELECT * FROM {TABLE_SOURCE}"
    
    # O Polars lê via SQLAlchemy de forma eficiente
    df = pl.read_database(query=query, connection=engine.connect())
    logging.info(f"Dados lidos: {df.shape[0]} linhas, {df.shape[1]} colunas")
    return df

def transform_data(df: pl.DataFrame) -> pl.DataFrame:
    """
    Aqui é onde a mágica do Polars acontece.
    Vamos simular uma transformação: criar uma coluna calculada e filtrar.
    """
    logging.info("Aplicando transformações...")
    
    # Exemplo: Vamos supor que a tabela tenha 'valor' e 'quantidade'
    # Vamos criar 'valor_total' e remover linhas com valor_total nulo
    if "valor" in df.columns and "quantidade" in df.columns:
        df_processed = df.with_columns(
            (pl.col("valor") * pl.col("quantidade")).alias("valor_total")
        ).filter(
            pl.col("valor_total").is_not_null()
        )
    else:
        # Fallback apenas para não quebrar o exemplo se a tabela não existir
        logging.warning("Colunas 'valor'/'quantidade' não encontradas. Retornando original.")
        df_processed = df
        
    logging.info(f"Transformação concluída. Shape final: {df_processed.shape}")
    return df_processed

def write_to_database(df: pl.DataFrame, engine):
    """Escreve o DataFrame transformado de volta no SQLite."""
    logging.info(f"Escrevendo dados na tabela {TABLE_TARGET}...")
    
    df.write_database(
        table_name=TABLE_TARGET,
        connection=engine,
        if_table_exists="replace"  # 'replace' para sobrescrever, 'append' para adicionar
    )
    logging.info("Escrita concluída com sucesso.")

if __name__ == "__main__":
    # 1. Conexão
    engine = create_engine_sqlite(DB_PATH)
    
    # 2. Leitura
    # try/except apenas para o caso de o banco ainda não existir
    try:
        df_raw = read_large_table(engine)
        
        # 3. Transformação
        df_final = transform_data(df_raw)
        
        # 4. Escrita
        write_to_database(df_final, engine)
        
    except Exception as e:
        logging.error(f"Erro no pipeline: {e}")
        logging.info("Dica: Verifique se a tabela 'vendas_raw' existe no banco.")