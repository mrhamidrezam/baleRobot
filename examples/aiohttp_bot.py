import asyncio
import os

from baleRobot import AsyncBaleClient


async def main() -> None:
    async with AsyncBaleClient(os.environ["BALE_TOKEN"], backend="aiohttp") as client:
        me = await client.get_me()
        print(me.username)


if __name__ == "__main__":
    asyncio.run(main())
