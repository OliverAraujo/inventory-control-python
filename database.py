
import sqlite3
from pathlib import Path

# Caminho onde o banco será armazenado
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "estoque.db"

def conectar():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def criar_banco():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT,
            quantidade INTEGER NOT NULL DEFAULT 0
                CHECK (quantidade >= 0),
            preco REAL NOT NULL DEFAULT 0
                CHECK (preco >= 0)
        )
    """)
    cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_produtos_nome
    ON produtos(nome)
    """)
    conexao.commit()
    conexao.close()

    print("Banco de dados criado com sucesso!")

if __name__ == "__main__":
    criar_banco()
