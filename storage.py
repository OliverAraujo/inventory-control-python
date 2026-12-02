"""JSON persistence for a single running inventory application."""
from database import conectar
import json
import os
import tempfile
from pathlib import Path
from inventory import normalize_name, validate_quantity

DEFAULT_PATH = Path(__file__).resolve().parent / "data" / "inventory.json"


def validate_products(products):
    if not isinstance(products, dict):
        raise ValueError("Inventory must be a JSON object.")
    for name, quantity in products.items():
        if normalize_name(name) != name:
            raise ValueError("Stored product names must be normalized.")
        validate_quantity(quantity, allow_zero=True)


def load_inventory(path=DEFAULT_PATH):
    path = Path(path)
    try:
        with path.open(encoding="utf-8") as source:
            products = json.load(source)
    except FileNotFoundError:
        return {}
    validate_products(products)
    return products


def save_inventory(products, path=DEFAULT_PATH):
    validate_products(products)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as target:
            temporary = Path(target.name)
            json.dump(products, target, ensure_ascii=False, indent=2)
            target.write("\n")
            target.flush()
            os.fsync(target.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def load_inventory_sql():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT nome, quantidade FROM produtos")

    produtos = cursor.fetchall()

    conexao.close()

    return dict(produtos)


def add_product_sql(nome, quantidade):
    nome = normalize_name(nome)
    validate_quantity(quantidade, allow_zero=True)

    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            INSERT INTO produtos (nome, quantidade)
            VALUES (?, ?)
        """, (nome, quantidade))

        conexao.commit()
    finally:
        conexao.close()


def update_product_sql(nome, quantidade):
    nome = normalize_name(nome)
    validate_quantity(quantidade, allow_zero=True)

    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            UPDATE produtos
            SET quantidade = ?
            WHERE nome = ?
        """, (quantidade, nome))

        conexao.commit()

        return cursor.rowcount > 0

    finally:
        conexao.close()



def delete_product_sql(nome):
    nome = normalize_name(nome)

    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            DELETE FROM produtos
            WHERE nome = ?
        """, (nome,))

        conexao.commit()

        return cursor.rowcount > 0

    finally:
        conexao.close()



def get_product_sql(product_id):
    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.execute("""
            SELECT id, nome, categoria, quantidade, preco
            FROM produtos
            WHERE id = ?
        """, (product_id,))

        produto = cursor.fetchone()

        return produto

    finally:
        conexao.close()



def save_inventory_sql(products):
    validate_products(products)

    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.executemany("""
            INSERT INTO produtos (nome, quantidade)
            VALUES (?, ?)
            ON CONFLICT(nome)
            DO UPDATE SET quantidade = excluded.quantidade
        """, products.items())

        conexao.commit()

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def migrate_json_to_sql():
    products = load_inventory()

    conexao = conectar()

    try:
        cursor = conexao.cursor()

        cursor.executemany("""
            INSERT INTO produtos (nome, quantidade)
            VALUES (?, ?)
            ON CONFLICT(nome) DO NOTHING
        """, products.items())

        conexao.commit()

    finally:
        conexao.close()
