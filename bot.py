import os
import asyncio
import json
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# Token ផ្ទាល់ (សាកល្បង) - បន្ទាប់ពីដំណើរការ សូមប្តូរទៅ .env វិញ
BOT_TOKEN = "9206587667:AAFDHYzaXxSAfN_jUXHx6sDFm0t1GKNYeSs"
REFERRAL_LINK = "https://one.toexness.com/boarding/sign-up/a/xau1989"
CONTACTS_FILE = "contacts.json"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

class ContactForm(StatesGroup):
    waiting_phone = State()

def main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 បើកគណនី Exness", url=REFERRAL_LINK)],
        [InlineKeyboardButton(text="📞 ផ្តល់លេខទូរស័ព្ទ (ស្ម័គ្រចិត្ត)", callback_data="give_phone")]
    ])

def phone_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 ផ្ញើលេខទូរស័ព្ទ", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def save_contact(user_id, username, phone, full_name=""):
    contact = {
        "user_id": user_id,
        "username": username,
        "full_name": full_name,
        "phone": phone,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    try:
        with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except:
        data = []
    data.append(contact)
    with open(CONTACTS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "សួស្ដី! សូមស្វាគមន៍មកកាន់ **IB Exness Connect** 📈\n\n"
        "👉 ចង់បើកគណនី Exness? ចុចប៊ូតុងខាងក្រោម\n"
        "👉 ចង់ទទួលសញ្ញា VIP? អាចផ្តល់លេខទូរស័ព្ទដោយស្ម័គ្រចិត្ត",
        reply_markup=main_keyboard(),
        parse_mode="Markdown"
    )

@dp.callback_query(F.data == "give_phone")
async def ask_phone(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "សូមផ្តល់លេខទូរស័ព្ទរបស់អ្នក (ស្ម័គ្រចិត្ត)៖",
        reply_markup=phone_keyboard()
    )
    await state.set_state(ContactForm.waiting_phone)
    await callback.answer()

@dp.message(ContactForm.waiting_phone, F.contact)
async def got_contact(message: types.Message, state: FSMContext):
    phone = message.contact.phone_number
    save_contact(message.from_user.id, message.from_user.username or "", phone, message.from_user.full_name)
    await message.answer(f"✅ អរគុណ! លេខ {phone} ត្រូវបានកត់ត្រាហើយ។", reply_markup=types.ReplyKeyboardRemove())
    await state.clear()

@dp.message(ContactForm.waiting_phone)
async def got_phone_text(message: types.Message, state: FSMContext):
    phone = message.text.strip()
    if phone.replace("+", "").replace(" ", "").isdigit() and len(phone) >= 8:
        save_contact(message.from_user.id, message.from_user.username or "", phone, message.from_user.full_name)
        await message.answer(f"✅ អរគុណ! លេខ {phone} ត្រូវបានកត់ត្រាហើយ។", reply_markup=types.ReplyKeyboardRemove())
    else:
        await message.answer("សូមផ្តល់លេខទូរស័ព្ទត្រឹមត្រូវ។")
        return
    await state.clear()

async def main():
    print("Bot is running...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
