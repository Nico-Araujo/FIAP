import sqlite3
import os
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from dotenv import load_dotenv

# --- CONFIGURAÇÃO & SECURITY ---
# 1. Carrega as variáveis do arquivo .env
load_dotenv()

# 2. Pega as configurações seguras
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, os.getenv("DB_FILENAME", "safety_industry.db"))
API_TOKEN = os.getenv("API_TOKEN")

# 3. Define o esquema de segurança (Header "x-api-key")
api_key_header = APIKeyHeader(name="x-api-key", auto_error=False)

app = FastAPI(
    title="Fiscal Indústria 4.0 API",
    description="API segura para telemetria de câmeras e gestão de segurança.",
    version="1.0.0"
)

# --- FUNÇÃO DE VERIFICAÇÃO DE SEGURANÇA ---
async def get_api_key(api_key_header: str = Security(api_key_header)):
    """Verifica se a requisição tem a chave de segurança correta."""
    if api_key_header == API_TOKEN:
        return api_key_header
    else:
        raise HTTPException(
            status_code=403, 
            detail="⛔ Acesso Negado: API Key inválida ou ausente."
        )

# --- MODELOS DE DADOS (PYDANTIC) ---

class Deteccao(BaseModel):
    classe: str
    confianca: float
    bbox: List[float]

class FramePayload(BaseModel):
    camera_id: int
    timestamp: Optional[str] = None
    deteccoes: List[Deteccao]

# --- FUNÇÕES AUXILIARES ---

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def verificar_regra_negocio(camera_id: int, deteccoes: List[Deteccao]):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT zona_risco, nome FROM cameras WHERE camera_id = ?", (camera_id,))
    camera = cursor.fetchone()
    conn.close()
    
    if not camera:
        return None
        
    zona_risco = camera['zona_risco']
    nome_camera = camera['nome']
    
    tem_capacete = any(d.classe == 'helmet' for d in deteccoes)
    tem_pessoa = any(d.classe == 'person' for d in deteccoes)
    tem_cabeca_exposta = any(d.classe == 'head' for d in deteccoes) 
    
    if zona_risco == 1:
        if tem_cabeca_exposta or (tem_pessoa and not tem_capacete):
            return {
                "tipo": "SEM_CAPACETE",
                "severidade": "ALTA",
                "mensagem": f"⚠️ PERIGO: Colaborador sem capacete identificado na {nome_camera}!"
            }
    return None

# --- ENDPOINTS ---

@app.get("/")
def health_check():
    return {"status": "online", "sistema": "Fiscal Indústria 4.0", "security": "active"}

# Exige a dependência get_api_key
@app.post("/receber-frame", status_code=201)
def receber_frame(payload: FramePayload, token: str = Depends(get_api_key)):
    """
    Recebe os metadados de um frame.
    🔒 EXIGE AUTENTICAÇÃO (API KEY).
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        ts = payload.timestamp or datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO registros (camera_id, caminho_frame, timestamp) VALUES (?, ?, ?)",
            (payload.camera_id, "secure_storage_blob", ts)
        )
        registro_id = cursor.lastrowid
        
        for d in payload.deteccoes:
            cursor.execute(
                "INSERT INTO deteccoes (registro_id, classe, confianca, x1, y1, x2, y2) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (registro_id, d.classe, d.confianca, d.bbox[0], d.bbox[1], d.bbox[2], d.bbox[3])
            )
            
        alerta = verificar_regra_negocio(payload.camera_id, payload.deteccoes)
        
        status_alerta = "Nenhum risco detectado"
        if alerta:
            cursor.execute(
                "INSERT INTO alertas (registro_id, tipo, severidade, mensagem, timestamp) VALUES (?, ?, ?, ?, ?)",
                (registro_id, alerta['tipo'], alerta['severidade'], alerta['mensagem'], ts)
            )
            status_alerta = "🚨 ALERTA GERADO!"
            
        conn.commit()
        return {"msg": "Dados processados com sucesso", "status_seguranca": status_alerta, "auth": "secure"}

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/alertas")
def listar_alertas():
    conn = get_db_connection()
    alertas = conn.execute("SELECT * FROM alertas ORDER BY timestamp DESC LIMIT 10").fetchall()
    conn.close()
    return {"alertas": alertas}

@app.get("/previsao-risco")
def previsao_ml():
    conn = get_db_connection()
    preds = conn.execute("SELECT * FROM previsoes_risco ORDER BY data_previsao DESC LIMIT 4").fetchall()
    conn.close()
    return {"previsoes": preds}