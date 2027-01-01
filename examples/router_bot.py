import asyncio
import os

from baleRobot import AsyncBaleClient, Router, Update, run_polling


async def main() -> None:
    async with AsyncBaleClient(os.environ["BALE_TOKEN"]) as bot:
        router = Router(username=(await bot.get_me()).username)

        @router.command("start")
        async def start(update: Update) -> None:
            msg = update.message
            if msg and msg.chat:
                await bot.send_message(
                    msg.chat.id, "سلام!", message_thread_id=msg.message_thread_id
                )

        await run_polling(bot, router)


if __name__ == "__main__":
    asyncio.run(main())
