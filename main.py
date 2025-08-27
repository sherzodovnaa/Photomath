# bot.py
import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.types import FSInputFile
from aiogram.filters import CommandStart, Command
from logic import extract_equation_from_image, solve_equation
from config import BOT_TOKEN

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Assalomu alaykum! Tenglama rasmi yuboring va men uni yechib beraman.")


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer("Botga tenglama rasmi yuboring. Masalan: 4x = 28 - 3x")


from aiogram.types import Message
from aiogram import Bot
import os
from logic import extract_equation_from_image, solve_equation


@dp.message(F.photo)
async def handle_photo(message: Message, bot: Bot):
    photo = message.photo[-1]
    file = await bot.get_file(photo.file_id)

    image_path = f"image_{message.message_id}.jpg"
    await bot.download_file(file.file_path, destination=image_path)

    await message.answer("Rasm qabul qilindi. Tenglama aniqlanmoqda...")

    equation = extract_equation_from_image(image_path)

    if os.path.exists(image_path):
        os.remove(image_path)

    if not equation:
        await message.answer("Tenglama topilmadi yoki OCR noto‘g‘ri o‘qidi.")
        return

    await message.answer(f"Topilgan ifoda: <code>{equation}</code>")

    try:
        result = solve_equation(equation)
        if isinstance(result, list) and result:
            javob = "\n".join([f"{k} = {v}" for r in result for k, v in r.items()])
        else:
            javob = str(result)

        await message.answer(f"Yechim:\n<code>{javob}</code>")
    except Exception as e:
        await message.answer(f"Yechishda xatolik:\n{e}")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
