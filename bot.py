import os
import logging
import asyncio
import pandas as pd
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, FSInputFile
from dotenv import load_dotenv


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

TEMP_DIR = "temp_files"
os.makedirs(TEMP_DIR, exist_ok=True)

@dp.message(F.document)
async def process_excel_to_txt(message: Message):
    document = message.document
    file_name = document.file_name

    if not (file_name.endswith('.xlsx') or file_name.endswith('.xls')):
        await message.reply("Неверный формат файла! Нужен формат **.xlsx** или **.xls**.")
        return

    stmessage = await message.reply("Файл получен. Начинаю обработку.")

    path1 = os.path.join(TEMP_DIR, f"{document.file_id}_{file_name}")
    path2 = os.path.splitext(path1)[0] + ".txt"

    try:
        file_info = await bot.get_file(document.file_id)
        await bot.download_file(file_info.file_path, path1)

        df = pd.read_excel(path1, header=None)

        df.to_csv(path2, sep='\t', index=False, header=False, encoding='utf-8')

        original_name = os.path.splitext(file_name)[0]
        final_filename = f"{original_name }.txt"

        result_file = FSInputFile(path2, filename=final_filename)
        await message.reply_document(result_file, caption="Готово! Твой файл успешно конвертирован.")
        
        await stmessage.delete()

    except Exception as e:
        logging.error(f"Ошибка при обработке файла: {e}")
        await stmessage.edit_text("Произошла ошибка при обработке файла.")

    finally:
        if os.path.exists(path1):
            os.remove(path1)
        if os.path.exists(path2):
            os.remove(path2)

@dp.message()
async def send_welcome(message: Message):
    await message.reply("Скинь мне файл `.xlsx` или `.xls`, и я конвертирую его в `.txt`.")

async def main():
    logging.info("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())