"""Set BALE_TOKEN and run python examples/hello.py."""

import os

from baleRobot import Bot, Context, filters

bot = Bot(os.environ["BALE_TOKEN"])


@bot.on_command("start", "help")
async def start(ctx: Context) -> None:
    await ctx.reply("سلام! یک پیام متنی بفرست.")


@bot.on_message(filters.private & filters.text())
async def echo(ctx: Context) -> None:
    await ctx.answer(ctx.message.text or "")


if __name__ == "__main__":
    bot.run()
