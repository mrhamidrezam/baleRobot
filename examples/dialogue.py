"""Small persistent form. Supply BALE_TOKEN and use /start in a private chat."""

import asyncio
import os

from baleRobot import (
    AsyncBaleClient,
    RateLimiter,
    Router,
    SQLiteStorage,
    Update,
    filters,
    run_polling,
)


async def main() -> None:
    async with AsyncBaleClient(os.environ["BALE_TOKEN"], limiter=RateLimiter(8)) as bot:
        me = await bot.get_me()
        router = Router(
            username=me.username, storage=SQLiteStorage("dialogue.sqlite3"), namespace=str(me.id)
        )

        @router.message(filters.private, filters.command("cancel", username=me.username))
        async def cancel(update: Update) -> None:
            await router.state_for(update).aclear()
            await bot.bind(update).reply("فرم لغو شد.")

        @router.message(filters.private, filters.command("start", username=me.username))
        async def begin(update: Update) -> None:
            await router.state_for(update).aset_state("name")
            await bot.bind(update).reply("اسمت چیه؟ برای لغو /cancel رو بفرست.")

        @router.at_state("name", filters.private, filters.text())
        async def finish(update: Update) -> None:
            ctx = bot.bind(update)
            name = (ctx.message.text or "").strip()
            if not 1 <= len(name) <= 64:
                await ctx.reply("اسم باید بین ۱ و ۶۴ حرف باشه.")
                return
            await ctx.reply(f"خوش اومدی {name}!")
            await router.state_for(update).aclear()

        await run_polling(bot, router, concurrency=4)


if __name__ == "__main__":
    asyncio.run(main())
