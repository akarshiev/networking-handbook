"""Local framing lab: TCP inlet -> framed Unix socket -> fixed TCP origin."""
import asyncio
import struct
import tempfile
from pathlib import Path

BLOCK = 8192


async def encode(reader, writer):
    # Prefix each block with its two-byte length. Zero means end of this direction.
    while True:
        data = await reader.read(BLOCK)
        writer.write(struct.pack("!H", len(data)) + data)
        await writer.drain()
        if not data:
            return


async def decode(reader, writer):
    while True:
        size, = struct.unpack("!H", await reader.readexactly(2))
        if size == 0:
            writer.write_eof()
            return
        if size > BLOCK:
            raise ValueError("Frame exceeds block size")
        # readexactly handles a frame split across several socket reads.
        writer.write(await reader.readexactly(size))
        await writer.drain()


async def relay(in_reader, in_writer, connect, inlet):
    writers = [in_writer]
    try:
        async with asyncio.timeout(15):
            out_reader, out_writer = await connect()
            writers.append(out_writer)
            forward, backward = (encode, decode) if inlet else (decode, encode)
            # One side may finish sending before its reply arrives.
            async with asyncio.TaskGroup() as group:
                group.create_task(forward(in_reader, out_writer))
                group.create_task(backward(out_reader, in_writer))
    except* (OSError, EOFError, ValueError) as errors:
        print("Tunnel session ended:", errors)
    finally:
        for writer in writers:
            writer.close()


async def main():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "hop.sock"
        def origin():
            return asyncio.open_connection("127.0.0.1", 9001)
        def hop():
            return asyncio.open_unix_connection(path)
        # The private Unix socket carries frames only between these two endpoints.
        async with await asyncio.start_unix_server(
            lambda r, w: relay(r, w, origin, False), path
        ), await asyncio.start_server(
            lambda r, w: relay(r, w, hop, True), "127.0.0.1", 9081
        ) as inlet:
            await inlet.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
