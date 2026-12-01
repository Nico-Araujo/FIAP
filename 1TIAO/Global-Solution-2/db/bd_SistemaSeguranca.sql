
-- 1. Câmeras monitoradas (Indústria 4.0)
CREATE TABLE cameras (
    camera_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    localizacao TEXT NOT NULL,
    zona_risco INTEGER DEFAULT 0 -- 0 = normal, 1 = obrigatória EPI
);

-- 2. Frame analisado pelo modelo (registro bruto)
CREATE TABLE registros (
    registro_id INTEGER PRIMARY KEY AUTOINCREMENT,
    camera_id INTEGER NOT NULL,
    caminho_frame TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    face_borrada INTEGER DEFAULT 1, 
    FOREIGN KEY (camera_id) REFERENCES cameras(camera_id)
);

-- 3. Detecções do modelo YOLO (helmet, head)
CREATE TABLE deteccoes (
    deteccao_id INTEGER PRIMARY KEY AUTOINCREMENT,
    registro_id INTEGER NOT NULL,
    classe TEXT NOT NULL,
    confianca REAL NOT NULL,
    x1 REAL,
    y1 REAL,
    x2 REAL,
    y2 REAL,
    FOREIGN KEY (registro_id) REFERENCES registros(registro_id)
);

-- 4. Alertas para o supervisor (bot/agente)
CREATE TABLE alertas (
    alerta_id INTEGER PRIMARY KEY AUTOINCREMENT,
    registro_id INTEGER NOT NULL,
    tipo TEXT NOT NULL,             -- exemplo: "SEM_CAPACETE"
    severidade TEXT DEFAULT 'ALTA', -- alta, média, baixa
    mensagem TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (registro_id) REFERENCES registros(registro_id)
);