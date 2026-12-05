import logging
from abc import ABC, abstractmethod
import polars as pl
from sqlalchemy import Engine

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DatabaseWriter(ABC):
    """Interface base para as estratégias de escrita no banco."""
    
    @abstractmethod
    def write(self, df: pl.DataFrame, table_name: str, engine: Engine) -> None:
        """Método que deve ser implementado por todas as estratégias."""
        pass


class PolarsWriter(DatabaseWriter):
    """Escrita usando a engine nativa padrão do Polars (SQLAlchemy/Pandas)."""
    
    def write(self, df: pl.DataFrame, table_name: str, engine: Engine) -> None:
        logging.info(f"[PolarsWriter] Escrevendo '{table_name}' via engine padrão (Pandas/SQLAlchemy)...")
        
        df.write_database(
            table_name=table_name,
            connection=engine,
            if_table_exists="replace"
        )
        logging.info("[PolarsWriter] Escrita concluída.")


class AdbcWriter(DatabaseWriter):
    def write(self, df: pl.DataFrame, table_name: str, engine) -> None:
        logging.info(f"[AdbcWriter] Escrevendo '{table_name}' via ADBC...")
        
        from adbc_driver_sqlite import dbapi
        with dbapi.connect("large_data.db") as conn:
            df.write_database(
                table_name=table_name,
                connection=conn,
                if_table_exists="replace",
                engine="adbc"
            )
        logging.info("[AdbcWriter] Escrita concluída.")