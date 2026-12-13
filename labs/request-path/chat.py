"""Local WebSocket room. Run separate clients to see server-initiated delivery."""
import asyncio
import sys
from aiohttp import ClientSession, WSMsgType, web


async def room(request):
    ws = web.WebSocketResponse(heartbeat=20, max_msg_size=2048)
    await ws.prepare(request)
    peers = request.app[PEERS]
    peers.add(ws)
    try:
        async for msg in ws:
            if msg.type == WSMsgType.TEXT:
                # Snapshot membership before awaiting writes. Bound slow sends.
                await asyncio.gather(*(deliver(peer, msg.data) for peer in list(peers)))
    finally:
        peers.discard(ws)
    return ws


async def deliver(peer, text):
    try:
        await asyncio.wait_for(peer.send_str(text), 1)
    except (TimeoutError, ConnectionError):
        await peer.close()


async def client(message):
    async with ClientSession() as session:
        async with session.ws_connect("http://127.0.0.1:9092/room") as ws:
            if message:
                await ws.send_str(message)
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    print(msg.data, flush=True)
                    if message:
                        return


PEERS = web.AppKey("peers", set)
if __name__ == "__main__":
    if sys.argv[1:2] == ["client"]:
        asyncio.run(client(" ".join(sys.argv[2:])))
    else:
        app = web.Application()
        app[PEERS] = set()
        app.router.add_get("/room", room)
        web.run_app(app, host="127.0.0.1", port=9092)
