"""Configuracoes do robo. Usuario e senha ficam no arquivo .env (nao aqui)."""
import os
from pathlib import Path

from dotenv import load_dotenv

PASTA = Path(__file__).resolve().parent
load_dotenv(PASTA / ".env")

URL = "https://geoprd.sabesp.com.br/sabespwfm/"

USUARIO = os.getenv("GEOCALL_USUARIO", "").strip()
SENHA = os.getenv("GEOCALL_SENHA", "")

# Periodo de execucao da busca
DATA_INICIO = os.getenv("DATA_INICIO", "01/10/2026").strip()
DATA_FIM = os.getenv("DATA_FIM", "30/11/2026").strip()

# Maximo de OSs por execucao (0 = sem limite)
LIMITE = int(os.getenv("LIMITE", "0") or 0)

# Lacre azul
MATERIAL = "1100000127"   # LACRE ANTIFRAUDE P HIDROMETRO COMPR 1,2M
DEPOSITO = "36001"        # Material da Contratada
QUANTIDADE = "1"

# TSS que levam lacre azul
TSS_AZUL = {
    "1350", "1355", "4550", "4670", "6452", "4660", "4540", "2161",
    "2140", "1490", "4560", "4630", "1555", "2120", "4655", "4635",
}

ARQUIVO_RESULTADO = PASTA / "resultado_lacre.csv"