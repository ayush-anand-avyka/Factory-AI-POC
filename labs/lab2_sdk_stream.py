"""Lab 2b: persistent session + streaming (API per docs.factory.com/sdk/python).

Exercise: print each message type/tool call. Inspect `msg` to see its fields,
then filter. Read-only prompt, so no autonomy needed.
"""
import asyncio
from pathlib import Path

from droid_sdk import Session


async def main() -> None:
    async with Session(cwd=Path.cwd()) as session:
        async with session.stream("List the files under app/ and explain pricing.py") as stream:
            async for msg in stream:
                print(type(msg).__name__, str(msg)[:200])
        print("RESULT:", stream.result)


asyncio.run(main())
