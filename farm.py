import asyncio
import json
import os
import requests
import websockets
from dotenv import load_dotenv, set_key

ENV_PATH = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(ENV_PATH)

async def heartbeat(ws, interval):
    while True:
        await asyncio.sleep(interval / 1000)
        await ws.send(json.dumps({"op": 1, "d": None}))

ASSET_KEY = "ss"

async def presence_loop(ws):
    import time
    activity = {
        "name": "22 Bot's",
        "type": 0,
        "details": "Farming call with The Best Bot",
        "state": "discord.gg/pYpqXX5PnE",
        "timestamps": {"start": int(time.time() * 1000)}
    }
    while True:
        await ws.send(json.dumps({
            "op": 3,
            "d": {
                "since": 0,
                "activities": [activity],
                "status": "online",
                "afk": False
            }
        }))
        await asyncio.sleep(15)

async def conectar(token, guild_id, channel_id):
    SELF_MUTE = True
    SELF_DEAF = False
    API = "https://discord.com/api/v10"

    res = requests.get(f"{API}/users/@me", headers={"Authorization": token})
    if res.status_code != 200:
        print("Token inválido!")
        return

    user = res.json()
    print(f"Logado como {user['username']} ({user['id']})!")

    uri = "wss://gateway.discord.gg/?v=10&encoding=json"

    async with websockets.connect(uri, max_size=10 * 1024 * 1024) as ws:
        hello = json.loads(await ws.recv())
        heartbeat_interval = hello["d"]["heartbeat_interval"]

        asyncio.create_task(heartbeat(ws, heartbeat_interval))

        await ws.send(json.dumps({
            "op": 2,
            "d": {
                "token": token,
                "properties": {
                    "$os": "windows",
                    "$browser": "chrome",
                    "$device": "pc"
                },
                "presence": {
                    "status": "online",
                    "afk": False
                }
            }
        }))

        while True:
            event = json.loads(await ws.recv())
            if event.get("t") == "READY":
                break

        await ws.send(json.dumps({
            "op": 4,
            "d": {
                "guild_id": guild_id,
                "channel_id": channel_id,
                "self_mute": SELF_MUTE,
                "self_deaf": SELF_DEAF
            }
        }))

        print("Entrou na call!")
        asyncio.create_task(presence_loop(ws))
        print("RPC ativado!")

        while True:
            try:
                await ws.recv()
            except:
                print("Desconectado, reconectando...")
                break


async def run(token, guild_id, channel_id):
    while True:
        try:
            await conectar(token, guild_id, channel_id)
        except Exception as e:
            print("Erro:", e)
            await asyncio.sleep(5)


def get_cfg(key, prompt, default=""):
    val = os.getenv(key, "")
    if val:
        return val
    val = input(f"{prompt}: ") or default
    if val:
        set_key(ENV_PATH, key, val)
    return val

def menu():
    print("1. Iniciar Farm (call + RPC)")
    print("2. Configurar")
    print("3. Sair")

    escolha = input("\nEscolha: ")

    if escolha == "1":
        TOKEN = get_cfg("TOKEN", "Token")
        GUILD_ID = get_cfg("GUILD_ID", "Server ID")
        CHANNEL_ID = get_cfg("CHANNEL_ID", "Voice Channel ID")
        return TOKEN, GUILD_ID, CHANNEL_ID

    if escolha == "2":
        TOKEN = get_cfg("TOKEN", "Token")
        GUILD_ID = get_cfg("GUILD_ID", "Server ID")
        CHANNEL_ID = get_cfg("CHANNEL_ID", "Voice Channel ID")
        print("\nConfiguração salva em .env!")
        return None

    return None

if __name__ == "__main__":
    config = menu()
    if config is None:
        print("Saindo...")
        exit()

    TOKEN, GUILD_ID, CHANNEL_ID = config
    asyncio.run(run(TOKEN, GUILD_ID, CHANNEL_ID))
    