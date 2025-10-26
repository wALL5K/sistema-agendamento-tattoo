import sqlite3

conn = sqlite3.connect('agendamentos.db')
cursor = conn.cursor()

# Adiciona coluna 'status' se não existir
try:
    cursor.execute('ALTER TABLE agendamentos ADD COLUMN status TEXT DEFAULT "ativo"')
    print("Coluna 'status' adicionada com sucesso!")
except sqlite3.OperationalError:
    print("Coluna 'status' já existe. Tudo certo!")

conn.commit()
conn.close()