import sqlite3

# Conecta (ou cria) o arquivo do banco de dados
conn = sqlite3.connect('agendamentos.db')

# Cria um "cursor" para executar comandos SQL
cursor = conn.cursor()

# Cria a tabela 'agendamentos' se ela não existir
cursor.execute('''
CREATE TABLE IF NOT EXISTS agendamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome_cliente TEXT NOT NULL,
    email_cliente TEXT NOT NULL,
    data_agendamento TEXT NOT NULL,
    hora_agendamento TEXT NOT NULL
)
''')

# Salva (confirma) as mudanças e fecha a conexão
conn.commit()
conn.close()

print("Banco de dados e tabela criados com sucesso!")