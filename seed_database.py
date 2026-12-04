"""
Script para gerar uma base SQLite sintética com milhões de registros.
Usado apenas para popular o ambiente de desenvolvimento/teste.
"""
import sqlite3
import random
import time
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

DB_PATH = "large_data.db"
TABLE_NAME = "vendas_raw"
TOTAL_ROWS = 5_000_000       # 5 milhões de registros
BATCH_SIZE = 50_000          # Inserção em lotes para não estourar memória

# Dados "realistas" para as colunas categóricas
PRODUTOS = [
    "Notebook", "Mouse", "Teclado", "Monitor", "Headset",
    "Webcam", "Cadeira Gamer", "Mesa Digitalizadora", "HD Externo", "SSD"
]
REGIOES = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]
CANAIS = ["Online", "Loja Física", "Marketplace", "Telefone"]


def create_table(conn: sqlite3.Connection):
    """Cria a tabela de origem caso não exista."""
    logging.info(f"Criando tabela '{TABLE_NAME}' se não existir...")
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            id INTEGER PRIMARY KEY,
            data_venda TEXT NOT NULL,
            produto TEXT NOT NULL,
            regiao TEXT NOT NULL,
            canal TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            valor_unitario REAL NOT NULL
        )
    """)
    conn.commit()


def generate_batch(start_id: int, size: int):
    """Gera um lote de tuplas para inserção em massa."""
    base_date = datetime(2023, 1, 1)
    batch = []
    for i in range(start_id, start_id + size):
        data_venda = (base_date + timedelta(days=random.randint(0, 730))).strftime("%Y-%m-%d")
        produto = random.choice(PRODUTOS)
        regiao = random.choice(REGIOES)
        canal = random.choice(CANAIS)
        quantidade = random.randint(1, 20)
        valor_unitario = round(random.uniform(50.0, 5000.0), 2)
        batch.append((i, data_venda, produto, regiao, canal, quantidade, valor_unitario))
    return batch


def seed():
    start = time.time()
    logging.info(f"Iniciando geração de {TOTAL_ROWS:,} registros em '{DB_PATH}'...")

    with sqlite3.connect(DB_PATH) as conn:
        # Performance: PRAGMAs para inserção em massa
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = OFF;")
        conn.execute("PRAGMA cache_size = 100000;")

        create_table(conn)

        # Verifica se já tem dados (evita duplicar)
        count = conn.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}").fetchone()[0]
        if count > 0:
            logging.warning(f"Tabela já possui {count:,} registros. Abortando seed.")
            return

        insert_sql = f"""
            INSERT INTO {TABLE_NAME}
            (id, data_venda, produto, regiao, canal, quantidade, valor_unitario)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        for start_id in range(1, TOTAL_ROWS + 1, BATCH_SIZE):
            # Ajusta o tamanho do último lote
            current_size = min(BATCH_SIZE, TOTAL_ROWS - start_id + 1)
            batch = generate_batch(start_id, current_size)
            conn.executemany(insert_sql, batch)
            conn.commit()

            progress = ((start_id + current_size - 1) / TOTAL_ROWS) * 100
            logging.info(f"Progresso: {progress:5.1f}% ({start_id + current_size - 1:,} registros)")

        # Cria índice para acelerar leituras futuras
        logging.info("Criando índice em 'data_venda'...")
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_data_venda ON {TABLE_NAME}(data_venda);")
        conn.commit()

    elapsed = time.time() - start
    logging.info(f"Seed concluído em {elapsed:.1f}s. Banco pronto em '{DB_PATH}'.")


if __name__ == "__main__":
    seed()