import os
import requests
import mysql.connector
from datetime import date

# ===============================
# CONFIGURAÇÕES (via Secrets)
# ===============================
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_NAME = os.getenv("DB_NAME")

TRUCKS_API_URL = os.getenv("TRUCKS_API_URL")
TRUCKS_USER = os.getenv("TRUCKS_USER")
TRUCKS_PASS = os.getenv("TRUCKS_PASS")

# ===============================
# BANCO
# ===============================
def get_db():
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )

# ===============================
# COLETA (placeholder)
# ===============================
def coletar_dados():
    """
    Aqui depois ligamos na API real da Trucks Control.
    """
    return [
        {
            "vei_id": 6953,
            "placa": "CLJ0485",
            "equipamento": 55,
            "motorista": "SEM MOTORISTA",
            "velocidade_media": 61.2,
            "rpm_medio": 2250,
            "horas_motor": 8.3,
            "consumo": 32.5,
            "nivel_combustivel": 58.0,
            "frenagens_bruscas": 2,
            "aceleracoes_bruscas": 1,
            "parado_motor_ligado": 0.7,
        }
    ]

# ===============================
# ETL
# ===============================
def main():
    conn = get_db()
    cur = conn.cursor()
    hoje = date.today()

    dados = coletar_dados()

    for d in dados:
        # VEICULOS
        cur.execute("""
            INSERT INTO veiculos (vei_id, placa, equipamento, motorista)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                placa = VALUES(placa),
                equipamento = VALUES(equipamento),
                motorista = VALUES(motorista)
        """, (
            d["vei_id"], d["placa"], d["equipamento"], d["motorista"]
        ))

        # TELEMETRIA
        cur.execute("""
            INSERT INTO telemetria_diaria
            (vei_id, data, velocidade_media, rpm_medio, horas_motor, consumo,
             nivel_combustivel, frenagens_bruscas, aceleracoes_bruscas, parado_motor_ligado)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                velocidade_media = VALUES(velocidade_media),
                rpm_medio = VALUES(rpm_medio),
                horas_motor = VALUES(horas_motor),
                consumo = VALUES(consumo),
                nivel_combustivel = VALUES(nivel_combustivel),
                frenagens_bruscas = VALUES(frenagens_bruscas),
                aceleracoes_bruscas = VALUES(aceleracoes_bruscas),
                parado_motor_ligado = VALUES(parado_motor_ligado)
        """, (
            d["vei_id"], hoje, d["velocidade_media"], d["rpm_medio"],
            d["horas_motor"], d["consumo"], d["nivel_combustivel"],
            d["frenagens_bruscas"], d["aceleracoes_bruscas"],
            d["parado_motor_ligado"]
        ))

    conn.commit()
    cur.close()
    conn.close()
    print("ETL executado com sucesso")

if __name__ == "__main__":
    main()
