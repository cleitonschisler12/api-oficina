import sqlite3

def conectar_banco():
    conexao = sqlite3.connect('api.db')
    conexao.execute('''PRAGMA foreign_keys = ON''')
    return conexao

def criar_banco():
    conexao = conectar_banco()
    cursor = conexao.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clientes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    cidade TEXT)''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS veiculos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    modelo TEXT NOT NULL,
    cliente_id INTEGER NOT NULL,
    
    FOREIGN KEY (cliente_id)
    REFERENCES clientes(id)
    )''')

    conexao.commit()
    conexao.close()