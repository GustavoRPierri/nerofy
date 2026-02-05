import asyncio
from fastapi import FastAPI
from dotenv import load_dotenv
from contextlib import asynccontextmanager
import json
import logging
import os
from datetime import datetime, timedelta
from core.pluggy import PluggyClient

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv("pluggy.env")

# Configurações globais extraídas do ambiente
PLUGGY_CLIENT_ID = os.getenv("PLUGGY_CLIENT_ID")
print(PLUGGY_CLIENT_ID)
PLUGGY_CLIENT_SECRET = os.getenv("PLUGGY_CLIENT_SECRET")
print(PLUGGY_CLIENT_SECRET)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the ML model
    pluggy =  PluggyClient(PLUGGY_CLIENT_ID, PLUGGY_CLIENT_SECRET)
    api_key = await pluggy.get_api_key()
    logger.info(f"Obtida API Key da Pluggy: {api_key}")
    logger.info("Servidor e workers de background iniciados.")
    yield

app = FastAPI(title="Pluggy Data Ingestion Producer",
              lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)
