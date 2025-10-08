import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message
from openai import OpenAI

# 🧩 API kalitlaringiz
API_KEY = "sk-y_caxvD5ZRryD6vPZ5UHFsxsnm1oT1X6J23hVkNlydT7AqReMsviGRhX4fCku4w_lViO_KOY_T3UZuoLN6__dQ"
TOKEN = "8236901115:AAHkc23de3s0VxRxk72F1e5AGICl7cWg7zM"

# 🧩 OpenAI client
client = OpenAI(
    base_url="https://api.langdock.com/openai/eu/v1",
    api_key=API_KEY
)

dp = Dispatcher()

# 🔹 Har bir foydalanuvchi uchun xotira (RAM ichida saqlanadi)
user_memory = {}


@dp.message(Command("start"))
async def command_start_handler(message: Message):
    user_memory[message.from_user.id] = []  # foydalanuvchining tarixini boshlaymiz
    await message.answer("Salom! Men sizning savollaringizni eslab qoluvchi GPT-botman 🤖")


@dp.message()
async def gpt_answer(msg: Message):
    user_id = msg.from_user.id

    # agar foydalanuvchi uchun tarix bo‘lmasa, yaratamiz
    if user_id not in user_memory:
        user_memory[user_id] = []

    # foydalanuvchi xabarini tarixga qo‘shamiz
    user_memory[user_id].append({"role": "user", "content": msg.text})

    # eng so‘nggi 10 ta xabarni yuboramiz (xotirani haddan oshirmaslik uchun)
    history = user_memory[user_id][-10:]

    try:
        # ChatGPT’ga so‘rov
        result = client.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": "Siz foydalanuvchiga foydali yordam beruvchi bot siz."},
                *history
            ]
        )

        answer = result.choices[0].message.content

        # Bot javobini ham tarixga qo‘shamiz
        user_memory[user_id].append({"role": "assistant", "content": answer})

        await msg.answer(answer)

    except Exception as e:
        await msg.answer(f"Xato yuz berdi!\n{e}")


# 🚀 Botni ishga tushirish
async def main():
    bot = Bot(token=TOKEN)
    print("🤖 Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())


