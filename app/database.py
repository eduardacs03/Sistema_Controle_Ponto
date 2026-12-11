import sqlite3

def get_db_connection(db_path="ponto.db"):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path="ponto.db"):
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS funcionarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cpf TEXT NOT NULL UNIQUE,
            carga_diaria INTEGER NOT NULL,
            carga_semanal INTEGER NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros_ponto (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            funcionario_id INTEGER NOT NULL,
            data TEXT NOT NULL,
            entrada TEXT NOT NULL,
            inicio_intervalo TEXT NOT NULL,
            fim_intervalo TEXT NOT NULL,
            saida TEXT NOT NULL,
            minutos_trabalhados INTEGER NOT NULL,
            FOREIGN KEY (funcionario_id) REFERENCES funcionarios (id)
        )
    """)
    
    conn.commit()
    conn.close()