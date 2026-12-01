import sqlite3
import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error

# --- CONFIGURAÇÃO ---

# 1. Define o caminho exato onde você quer salvar
caminho_da_pasta = r"C:\Users\nicoa\OneDrive\Desktop\notebooks-ml"

# 2. Garante que a pasta existe (cria se não existir)
if not os.path.exists(caminho_da_pasta):
    os.makedirs(caminho_da_pasta)
    print(f"📁 Pasta criada: {caminho_da_pasta}")

# 3. Define o nome completo do arquivo
DB_NAME = os.path.join(caminho_da_pasta, "safety_industry.db")

print(f"📂 O Banco de Dados será salvo em: {DB_NAME}")

# 1. FUNÇÃO PARA INICIALIZAR O BANCO
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Script SQL Original da Vitória
    sql_script = """
    CREATE TABLE IF NOT EXISTS cameras (
        camera_id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        localizacao TEXT NOT NULL,
        zona_risco INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS registros (
        registro_id INTEGER PRIMARY KEY AUTOINCREMENT,
        camera_id INTEGER NOT NULL,
        caminho_frame TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        face_borrada INTEGER DEFAULT 1, 
        FOREIGN KEY (camera_id) REFERENCES cameras(camera_id)
    );

    CREATE TABLE IF NOT EXISTS deteccoes (
        deteccao_id INTEGER PRIMARY KEY AUTOINCREMENT,
        registro_id INTEGER NOT NULL,
        classe TEXT NOT NULL,
        confianca REAL NOT NULL,
        x1 REAL, y1 REAL, x2 REAL, y2 REAL,
        FOREIGN KEY (registro_id) REFERENCES registros(registro_id)
    );

    CREATE TABLE IF NOT EXISTS alertas (
        alerta_id INTEGER PRIMARY KEY AUTOINCREMENT,
        registro_id INTEGER NOT NULL,
        tipo TEXT NOT NULL,
        severidade TEXT DEFAULT 'ALTA',
        mensagem TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (registro_id) REFERENCES registros(registro_id)
    );
    
    -- ADICIONAL: Tabela para guardar as previsões do ML (para o R ler depois)
    CREATE TABLE IF NOT EXISTS previsoes_risco (
        previsao_id INTEGER PRIMARY KEY AUTOINCREMENT,
        camera_id INTEGER,
        hora_do_dia INTEGER,
        probabilidade_risco REAL,
        data_previsao DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """
    cursor.executescript(sql_script)
    
    # Verificar se já temos câmeras, se não, criar
    cursor.execute("SELECT count(*) FROM cameras")
    if cursor.fetchone()[0] == 0:
        print("Criando câmeras simuladas...")
        # Usando # para comentários em Python
        cameras = [
            ("Cam 01 - Entrada", "Setor A", 0),
            ("Cam 02 - Máquinas Pesadas", "Setor B", 1), # Zona de Risco
            ("Cam 03 - Montagem", "Setor C", 0),
            ("Cam 04 - Caldeira", "Setor D", 1) # Zona de Risco
        ]
        cursor.executemany("INSERT INTO cameras (nome, localizacao, zona_risco) VALUES (?,?,?)", cameras)
    
    conn.commit()
    conn.close()

# 2. FUNÇÃO PARA GERAR DADOS SINTÉTICOS (SIMULAÇÃO)
def generate_fake_data(days=30):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Verifica se já tem dados para não duplicar se rodar 2x
    cursor.execute("SELECT count(*) FROM registros")
    if cursor.fetchone()[0] > 0:
        print("Dados já existem. Pulando geração.")
        conn.close()
        return

    print(f"Gerando {days} dias de histórico simulado...")
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    current_date = start_date
    while current_date <= end_date:
        # Simular turnos (8h as 18h)
        if 8 <= current_date.hour <= 18:
            # Simulando: Câmeras de risco (2 e 4) têm mais incidentes à tarde (14h-16h)
            cameras = [1, 2, 3, 4]
            for cam in cameras:
                # Chance base de incidente
                chance = 0.05 
                
                # Aumenta chance se for zona de risco e horário de cansaço
                if cam in [2, 4] and 14 <= current_date.hour <= 16:
                    chance = 0.40 # 40% de chance de alguém tirar o capacete
                
                if np.random.random() < chance:
                    # 1. Criar Registro
                    cursor.execute("INSERT INTO registros (camera_id, caminho_frame, timestamp) VALUES (?, ?, ?)",
                                   (cam, f"/imgs/rec_{current_date.strftime('%Y%m%d%H%M')}.jpg", current_date))
                    registro_id = cursor.lastrowid
                    
                    # 2. Criar Alerta
                    cursor.execute("""
                        INSERT INTO alertas (registro_id, tipo, severidade, mensagem, timestamp) 
                        VALUES (?, 'SEM_CAPACETE', 'ALTA', 'Operador detectado sem capacete em zona de risco', ?)
                    """, (registro_id, current_date))
        
        current_date += timedelta(minutes=30) # Avança de 30 em 30 min
    
    conn.commit()
    print("Dados históricos gerados com sucesso!")
    conn.close()

# 3. TREINAMENTO E PREVISÃO (MACHINE LEARNING)
def train_model_and_predict():
    conn = sqlite3.connect(DB_NAME)
    
    # --- CORREÇÃO AQUI: USANDO JOIN PARA PEGAR O CAMERA_ID ---
    query = """
    SELECT 
        strftime('%H', a.timestamp) as hora,
        r.camera_id,
        COUNT(*) as total_alertas
    FROM alertas a
    JOIN registros r ON a.registro_id = r.registro_id
    GROUP BY hora, r.camera_id
    """
    df = pd.read_sql_query(query, conn)
    
    if df.empty:
        print("Sem dados para treinar.")
        return

    # B. Preparar Features (X) e Target (y)
    X = df[['hora', 'camera_id']]
    y = df['total_alertas']
    
    # C. Treinar Modelo (Random Forest)
    print("Treinando modelo de previsão de risco...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)
    
    # D. Fazer Previsões para o "Futuro" (Para o Dashboard mostrar)
    print("Gerando previsões de risco para os próximos turnos...")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM previsoes_risco") # Limpa previsões antigas
    
    # Prever risco para cada câmera em cada hora do dia (08h as 18h)
    for cam in [1, 2, 3, 4]:
        for h in range(8, 19):
            input_data = pd.DataFrame({'hora': [str(h).zfill(2)], 'camera_id': [cam]})
            risco_previsto = model.predict(input_data)[0]
            
            # Normalizar risco (apenas visual)
            if risco_previsto < 0: risco_previsto = 0
            
            cursor.execute("""
                INSERT INTO previsoes_risco (camera_id, hora_do_dia, probabilidade_risco)
                VALUES (?, ?, ?)
            """, (cam, h, risco_previsto))
            
    conn.commit()
    conn.close()
    print("✅ Modelo treinado e previsões salvas no Banco de Dados!")

if __name__ == "__main__":
    init_db()              # 1. Cria tabelas
    generate_fake_data()   # 2. Cria histórico falso
    train_model_and_predict() # 3. Treina IA e salva previsões
    
    if os.path.exists(DB_NAME):
        print(f"\n✅ SUCESSO! O arquivo foi criado em: {DB_NAME}")
        print(f"Tamanho do arquivo: {os.path.getsize(DB_NAME) / 1024:.2f} KB")