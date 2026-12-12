import requests
import time
import random

mitandao = ["M-Pesa", "Tigo Pesa", "Airtel Money", "Halopesa"]
aina_za_muamala = ["Kutoa (Withdraw)", "Kuweka (Deposit)", "Kutuma (Send)"]

# Hii ni funguo yetu ya siri
headers = {
    "x-api-key": "Mfumo_Wakala_Siri_2024"
}

print("Simulator imeanza (Ina API Key)...")

while True:
    muamala = {
        "mtandao": random.choice(mitandao),
        "kiasi": random.randint(1000, 500000),
        "aina": random.choice(aina_za_muamala)
    }
    
    try:
        # Tumeongeza 'headers=headers' hapa
        response = requests.post("http://127.0.0.1:8000/pokea-muamala", json=muamala, headers=headers)
        
        if response.status_code == 200:
            print(f"Muamala umefanikiwa: {muamala['mtandao']} - {muamala['kiasi']} TZS")
        else:
            print(f"Imekataliwa! Kosa: {response.json()}")
            
    except Exception as e:
        print(f"Haijaunganisha: {e}")
        
    time.sleep(5)