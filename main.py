import argparse
import logging
import time
from sqlalchemy import create_engine

# Importando nossas classes refatoradas
from src.writer import PolarsWriter, AdbcWriter
from src.pipeline import read_table, transform_data

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DB_PATH = "large_data.db"
TABLE_SOURCE = "vendas_raw"
TABLE_TARGET = "vendas_processed"

def main():
    # Configuração da Interface de Linha de Comando (CLI)
    parser = argparse.ArgumentParser(description="Pipeline de Dados Polars -> SQLite")
    parser.add_argument(
        "engine", 
        type=int, 
        choices=[1, 2], 
        help="Escolha a engine de escrita: 1 para Polars(Padrão), 2 para ADBC"
    )
    args = parser.parse_args()

    # Injeção de Dependência baseada na escolha do usuário
    writer_strategy = None
    if args.engine == 1:
        writer_strategy = PolarsWriter()
    elif args.engine == 2:
        writer_strategy = AdbcWriter()

    # Conexão (SQLite)
    engine = create_engine(f"sqlite:///{DB_PATH}")
    
    start_time = time.time()
    
    try:
        # 1. Extração
        df_raw = read_table(engine, TABLE_SOURCE)
        
        # 2. Transformação
        df_final = transform_data(df_raw)
        
        # 3. Carga (usando a estratégia escolhida)
        writer_strategy.write(df_final, TABLE_TARGET, engine)
        
        elapsed = time.time() - start_time
        logging.info(f"Pipeline finalizado com sucesso em {elapsed:.2f} segundos!")
        
    except Exception as e:
        logging.error(f"Erro no pipeline: {e}")

if __name__ == "__main__":
    main()