from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime
from flask_mail import Mail, Message
import os

app = Flask(__name__)

# Configuração do Flask-Mail
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'seu.email@gmail.com'
app.config['MAIL_PASSWORD'] = 'sua_senha_app'
mail = Mail(app)

# Função para inicializar o banco de dados
def init_db():
    """Cria o banco de dados e tabelas se não existirem"""
    conn = sqlite3.connect('agendamentos.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_cliente TEXT NOT NULL,
            email_cliente TEXT NOT NULL,
            data_agendamento TEXT NOT NULL,
            hora_agendamento TEXT NOT NULL,
            status TEXT DEFAULT "ativo"
        )
    ''')
    conn.commit()
    conn.close()

# Chama a função para garantir que o banco existe
init_db()

# Função útil para conectar ao banco
def get_db_connection():
    conn = sqlite3.connect('agendamentos.db')
    conn.row_factory = sqlite3.Row
    return conn

# Função para enviar email
def enviar_email_confirmacao(nome_cliente, email_cliente, data, hora):
    try:
        # SIMULAÇÃO - Em produção, trocar por email real
        print("=" * 50)
        print("📧 EMAIL DE CONFIRMAÇÃO (SIMULAÇÃO)")
        print("=" * 50)
        print(f"Para: {nome_cliente} <{email_cliente}>")
        print(f"Assunto: ✅ Confirmação de Agendamento - Studio Tattoo")
        print(f"Data: {data} às {hora}")
        print("=" * 50)
        return True
    except Exception as e:
        print(f"❌ Erro no envio de email: {str(e)}")
        return False

@app.route("/")
def homepage():
    return '''
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Studio Tattoo - Sistema de Agendamento</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            .hero-section {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 4rem 0;
                text-align: center;
            }
            .feature-icon {
                font-size: 3rem;
                margin-bottom: 1rem;
            }
        </style>
    </head>
    <body>
        <div class="hero-section">
            <div class="container">
                <h1 class="display-4">🎨 Studio Art Tattoo</h1>
                <p class="lead">Sistema Profissional de Agendamento</p>
                <div class="mt-4">
                    <a href="/form" class="btn btn-light btn-lg me-2">📅 Fazer Agendamento</a>
                    <a href="/lista_ativos" class="btn btn-outline-light btn-lg">👁️ Ver Agendamentos</a>
                </div>
            </div>
        </div>

        <div class="container mt-5">
            <div class="row text-center">
                <div class="col-md-4">
                    <div class="feature-icon">⚡</div>
                    <h3>Rápido</h3>
                    <p>Agendamento instantâneo 24/7</p>
                </div>
                <div class="col-md-4">
                    <div class="feature-icon">✅</div>
                    <h3>Confiavel</h3>
                    <p>Confirmação imediata e segura</p>
                </div>
                <div class="col-md-4">
                    <div class="feature-icon">🔄</div>
                    <h3>Flexível</h3>
                    <p>Altere ou cancele quando quiser</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route("/form")
def exibir_form():
    return render_template("agendar.html")

@app.route("/agendar", methods=['POST'])
def receber_agendamento():
    try:
        # Pega os dados do formulário
        nome = request.form['nome_cliente']
        email = request.form['email_cliente']
        data = request.form['data_agendamento']
        hora = request.form['hora_agendamento']

        print(f"Tentando agendar: {nome}, {email}, {data}, {hora}")

        # Validação básica de email
        if '@' not in email or '.' not in email.split('@')[-1]:
            return "<h1>Email inválido!</h1> <p>Por favor, insira um email válido.</p> <a href='/form'>Voltar</a>"

        # Validação: Não permitir agendamento no passado
        data_hora_agendamento = datetime.strptime(f"{data} {hora}", "%Y-%m-%d %H:%M")
        if data_hora_agendamento < datetime.now():
            return "<h1>Erro!</h1> <p>Não é possível agendar para uma data/hora no passado.</p> <a href='/form'>Voltar</a>"

        # Conecta ao banco
        conn = get_db_connection()

        # VERIFICA SE JÁ EXISTE AGENDAMENTO NO MESMO DIA E HORA
        agendamento_existente = conn.execute(
            'SELECT * FROM agendamentos WHERE data_agendamento = ? AND hora_agendamento = ?',
            (data, hora)
        ).fetchone()

        if agendamento_existente:
            conn.close()
            return f"<h1>Horário Indisponível!</h1> <p>Já existe um agendamento para {data} às {hora}. Por favor, escolha outro horário.</p> <a href='/form'>Voltar</a>"

        # Se não houver conflito, insere no banco
        conn.execute('INSERT INTO agendamentos (nome_cliente, email_cliente, data_agendamento, hora_agendamento) VALUES (?, ?, ?, ?)',
                    (nome, email, data, hora))
        conn.commit()
        conn.close()

        # TENTAR ENVIAR EMAIL (não bloqueia se falhar)
        try:
            enviar_email_confirmacao(nome, email, data, hora)
        except Exception as e:
            print(f"Aviso: Email não pôde ser enviado, mas o agendamento foi salvo. Erro: {e}")

        return f'''
        <h1>Agendamento Confirmado! ✅</h1>
        <p><strong>Obrigado, {nome}!</strong></p>
        <p>Sua sessão foi agendada para <strong>{data} às {hora}</strong>.</p>
        <p>Enviamos uma confirmação para: <strong>{email}</strong></p>
        <br>
        <a href="/form">📅 Fazer outro agendamento</a>
        '''
    
    except Exception as e:
        return f"<h1>Erro no servidor!</h1><p>Detalhes: {str(e)}</p>"

@app.route("/lista")
def ver_agendamentos():
    try:
        conn = get_db_connection()
        agendamentos_db = conn.execute('SELECT * FROM agendamentos ORDER BY data_agendamento, hora_agendamento').fetchall()
        conn.close()
        return render_template("lista.html", agendamentos=agendamentos_db)
    except Exception as e:
        return f"<h1>Erro ao carregar agendamentos!</h1><p>{str(e)}</p>"

# Rota para CANCELAR um agendamento
@app.route("/cancelar/<int:agendamento_id>")
def cancelar_agendamento(agendamento_id):
    try:
        conn = get_db_connection()
        
        # Primeiro verifica se o agendamento existe
        agendamento = conn.execute(
            'SELECT * FROM agendamentos WHERE id = ?', 
            (agendamento_id,)
        ).fetchone()
        
        if not agendamento:
            conn.close()
            return "<h1>Erro!</h1><p>Agendamento não encontrado.</p>"
        
        # Se existe, faz o cancelamento
        conn.execute(
            'UPDATE agendamentos SET status = "cancelado" WHERE id = ?', 
            (agendamento_id,)
        )
        conn.commit()
        conn.close()
        
        # Redireciona para a lista de ativos (mais útil)
        return redirect('/lista_ativos')
        
    except Exception as e:
        return f"<h1>Erro ao cancelar!</h1><p>Detalhes: {str(e)}</p>"

# Rota para VER apenas agendamentos ATIVOS
@app.route("/lista_ativos")
def ver_agendamentos_ativos():
    try:
        conn = get_db_connection()
        agendamentos_db = conn.execute(
            'SELECT * FROM agendamentos WHERE status = "ativo" ORDER BY data_agendamento, hora_agendamento'
        ).fetchall()
        conn.close()
        return render_template("lista.html", agendamentos=agendamentos_db)
    except Exception as e:
        return f"<h1>Erro ao carregar agendamentos!</h1><p>{str(e)}</p>"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)