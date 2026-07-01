"""Traspasa la tabla gastos_david de Azure SQL Database a Supabase (Postgres)."""

import os
import sys

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

AZURE_SQL_SERVER = os.environ["AZURE_SQL_SERVER"]
AZURE_SQL_DATABASE = os.environ["AZURE_SQL_DATABASE"]
AZURE_SQL_USER = os.environ["AZURE_SQL_USER"]
AZURE_SQL_PASSWORD = os.environ["AZURE_SQL_PASSWORD"]
AZURE_SQL_PORT = os.environ.get("AZURE_SQL_PORT", "1433")

SUPABASE_DB_URL = os.environ["SUPABASE_DB_URL"]

SOURCE_TABLE = os.environ.get("SOURCE_TABLE", "gastos_david")
DEST_TABLE = os.environ.get("DEST_TABLE", "gastos_david")


def build_azure_engine():
    url = (
        f"mssql+pyodbc://{AZURE_SQL_USER}:{AZURE_SQL_PASSWORD}"
        f"@{AZURE_SQL_SERVER}:{AZURE_SQL_PORT}/{AZURE_SQL_DATABASE}"
        f"?driver=ODBC+Driver+18+for+SQL+Server"
    )
    return create_engine(url)


def build_supabase_engine():
    return create_engine(SUPABASE_DB_URL)


def main():
    azure_engine = build_azure_engine()
    supabase_engine = build_supabase_engine()

    print(f"Leyendo tabla '{SOURCE_TABLE}' desde Azure SQL...")
    df = pd.read_sql_table(SOURCE_TABLE, azure_engine)
    print(f"  {len(df)} filas leidas.")

    print(f"Reemplazando datos de '{DEST_TABLE}' en Supabase...")
    with supabase_engine.begin() as conn:
        conn.execute(text(f'TRUNCATE TABLE "{DEST_TABLE}"'))
        df.to_sql(DEST_TABLE, conn, if_exists="append", index=False)
    print(f"  {len(df)} filas escritas.")

    print("Traspaso completado.")


if __name__ == "__main__":
    try:
        main()
    except KeyError as e:
        print(f"Falta la variable de entorno {e}. Revisa tu archivo .env (ver .env.example).", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error durante el traspaso: {e}", file=sys.stderr)
        sys.exit(1)
