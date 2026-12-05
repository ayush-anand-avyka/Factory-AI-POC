"""Lab 2a: SDK one-shot (API per docs.factory.com/sdk/python)."""
import asyncio

from droid_sdk import run


async def main() -> None:
    result = await run("Summarize this repository in 5 bullets. Do not modify files.")
    print("success:", result.success)
    print(result.text)


asyncio.run(main())
