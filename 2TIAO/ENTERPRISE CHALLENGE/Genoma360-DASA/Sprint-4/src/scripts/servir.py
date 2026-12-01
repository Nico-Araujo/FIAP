import os
import uvicorn
from src.backend.config import ROOT

if __name__=='__main__':
    uvicorn.run('src.backend.api.main:app',host=os.getenv('HOST','127.0.0.1'),port=int(os.getenv('PORT','8000')),access_log=False)
