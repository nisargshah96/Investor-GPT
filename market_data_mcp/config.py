import os
from dotenv import load_dotenv
import boto3
import json
from pathlib import Path

# Load .env explicitly from project root
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings:
    def __init__(self):
        self.ENV = os.getenv("ENV", "local")

        if self.ENV == "aws":
            self.API_KEY = self.get_secret("MCP_API_KEY")
            self.ALPHA_VANTAGE_KEY = self.get_secret("ALPHA_VANTAGE_KEY")
            self.DISCORD_WEBHOOK_URL = self.get_secret("DISCORD_WEBHOOK_URL")
        else:
            self.API_KEY = os.getenv("API_KEY")
            self.ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY")
            self.DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")

    def get_secret(self, secret_name: str):
        client = boto3.client("secretsmanager", region_name=os.getenv("AWS_REGION", "ap-south-1"))
        try:
            resp = client.get_secret_value(SecretId=secret_name)
            return json.loads(resp["SecretString"]).get(secret_name)
        except Exception as e:
            print(f"[WARN] Failed to fetch secret {secret_name}: {e}")
            return None

settings = Settings()
