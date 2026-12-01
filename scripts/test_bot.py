
import asyncio
import json
import sys
import websockets


async def run_bot(player_id, url):
    async with websockets.connect(url) as ws:
        await ws.send(json.dumps({
            "type": "join",
            "player_id": player_id,
            "name": f"TestBot_{player_id}"
        }))

        pending = False

        async for raw in ws:
            message = json.loads(raw)

            if message["type"] == "error":
                print("Error:", message["message"], flush=True)
                pending = False

            elif message["type"] == "action_result":
                pending = False

            elif message["type"] == "state":
                state = message["payload"]

                if pending or state["current_turn"] != player_id:
                    continue

                me = next(
                    p for p in state["players"]
                    if p["id"] == player_id
                )

                action = (
                    "check"
                    if me["bet"] == state["current_bet"]
                    else "call"
                )

                await ws.send(json.dumps({
                    "type": "action",
                    "action": action
                }))

                print(f"{player_id} chose {action}", flush=True)
                pending = True


if __name__ == "__main__":
    player_id = sys.argv[1]
    url = sys.argv[2] if len(sys.argv) > 2 else "ws://localhost:8000/ws"

    asyncio.run(run_bot(player_id, url))
