import aiohttp
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class PluggyClient:
    """
    Cliente assíncrono para interação com a API da Pluggy.
    
    Atributos:
        client_id (str): Credencial de cliente Pluggy.
        client_secret (str): Segredo do cliente Pluggy.
        api_key (str): Chave temporária de acesso à API (expira em 2h).
        expires_at (datetime): Timestamp de expiração da api_key.
    """
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.api_key = None
        self.expires_at = None
        self.base_url = "https://api.pluggy.ai"

    async def _authenticate(self):
        """Realiza a autenticação na Pluggy para obter uma nova API Key."""
        payload = {"clientId": self.client_id, 
                   "clientSecret": self.client_secret}
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/auth", json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    self.api_key = data["apiKey"]
                    self.expires_at = datetime.now() + timedelta(hours=2)
                    logger.info("Autenticado na Pluggy com sucesso.")
                else:
                    raise Exception(f"Erro de autenticação Pluggy: {resp.status}")
                    
    async def get_api_key(self):
        """Retorna a API Key atual ou gera uma nova se estiver expirada."""
        if not self.api_key or datetime.now() >= self.expires_at:
            await self._authenticate()
        return self.api_key
    
    async def fetch_transactions(self, account_id: str = None):
        """Busca transações da API Pluggy filtradas por conta, se fornecido."""
        api_key = await self.get_api_key()
        headers = {"apiKey": api_key, 
                   "Cache-Control": "no-cache",
                   "accept": "application/json"}
        params = {}
        if account_id: params["accountId"] = account_id
        
        # /transactions?accountId=d619cfde-a8d7-4fe0-a10d-6de488bde4e0&from=2020-01-01&to=2020-02-01&page=1&pageSize=50
        async with aiohttp.ClientSession() as session: 
            async with session.get(f"{self.base_url}/transactions", headers=headers, params=params) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("results", [])
                return []

