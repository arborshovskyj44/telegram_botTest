import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

# === Конфігурація ===
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"  # Замініть на токен від @BotFather

# === Налаштування логування ===
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === Ініціалізація ===
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# ============================================================
# КЛАВІАТУРИ (Buttons & Menus)
# ============================================================

def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Головне меню (Reply keyboard — знизу екрана)"""
    builder = ReplyKeyboardBuilder()
    builder.button(text="📋 Каталог")
    builder.button(text="🛒 Кошик")
    builder.button(text="👤 Профіль")
    builder.button(text="⚙️ Налаштування")
    builder.button(text="ℹ️ Допомога")
    builder.adjust(2, 2, 1)  # 2 кнопки в першому ряді, 2 в другому, 1 в третьому
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=False)


def get_catalog_keyboard() -> InlineKeyboardMarkup:
    """Інлайн-клавіатура каталогу (під повідомленням)"""
    builder = InlineKeyboardBuilder()
    builder.button(text="📱 Смартфони", callback_data="cat:smartphones")
    builder.button(text="💻 Ноутбуки", callback_data="cat:laptops")
    builder.button(text="🎧 Аудіо", callback_data="cat:audio")
    builder.button(text="🎮 Ігри", callback_data="cat:games")
    builder.button(text="🔙 Назад", callback_data="nav:main")
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def get_product_keyboard(product_id: str) -> InlineKeyboardMarkup:
    """Клавіатура товару"""
    builder = InlineKeyboardBuilder()
    builder.button(text="➕ Додати в кошик", callback_data=f"cart:add:{product_id}")
    builder.button(text="📝 Деталі", callback_data=f"prod:details:{product_id}")
    builder.button(text="🔙 До каталогу", callback_data="nav:catalog")
    builder.adjust(2, 1)
    return builder.as_markup()


def get_settings_keyboard() -> InlineKeyboardMarkup:
    """Меню налаштувань"""
    builder = InlineKeyboardBuilder()
    builder.button(text="🔔 Сповіщення", callback_data="set:notifications")
    builder.button(text="🌐 Мова", callback_data="set:language")
    builder.button(text="🎨 Тема", callback_data="set:theme")
    builder.button(text="🔙 Назад", callback_data="nav:main")
    builder.adjust(2, 1, 1)
    return builder.as_markup()


def get_confirm_keyboard(action: str, item_id: str) -> InlineKeyboardMarkup:
    """Підтвердження дії (Так/Ні)"""
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Так", callback_data=f"confirm:{action}:{item_id}")
    builder.button(text="❌ Ні", callback_data=f"cancel:{action}")
    builder.adjust(2)
    return builder.as_markup()


# ============================================================
# ДАНІ (Мок-дані для прикладу)
# ============================================================

CATALOG = {
    "smartphones": [
        {"id": "iphone15", "name": "iPhone 15 Pro", "price": 45000, "desc": "Новий флагман від Apple"},
        {"id": "samsung_s24", "name": "Samsung Galaxy S24", "price": 42000, "desc": "Android флагман з AI"},
        {"id": "xiaomi_14", "name": "Xiaomi 14 Ultra", "price": 38000, "desc": "Кamera-флагман"},
    ],
    "laptops": [
        {"id": "macbook_m3", "name": "MacBook Pro M3", "price": 120000, "desc": "Потужний ноутбук для профі"},
        {"id": "thinkpad_x1", "name": "ThinkPad X1 Carbon", "price": 95000, "desc": "Бізнес-ультрабук"},
    ],
    "audio": [
        {"id": "airpods_pro", "name": "AirPods Pro 2", "price": 12000, "desc": "Шумозаглушення + простіровий звук"},
        {"id": "sony_wh1000", "name": "Sony WH-1000XM5", "price": 15000, "desc": "Найкраще шумозаглушення"},
    ],
    "games": [
        {"id": "ps5", "name": "PlayStation 5", "price": 25000, "desc": "Консоля нового покоління"},
        {"id": "switch", "name": "Nintendo Switch OLED", "price": 14000, "desc": "Портативна консоль"},
    ],
}

# Простий in-memory кошик (у реальному боті — БД/Redis)
user_carts: dict[int, list[dict]] = {}


def get_cart(user_id: int) -> list[dict]:
    return user_carts.setdefault(user_id, [])


def add_to_cart(user_id: int, product: dict):
    cart = get_cart(user_id)
    # Перевіряємо, чи вже є товар
    for item in cart:
        if item["id"] == product["id"]:
            item["qty"] += 1
            return
    cart.append({**product, "qty": 1})


def remove_from_cart(user_id: int, product_id: str):
    cart = get_cart(user_id)
    user_carts[user_id] = [item for item in cart if item["id"] != product_id]


def get_cart_total(user_id: int) -> int:
    return sum(item["price"] * item["qty"] for item in get_cart(user_id))


# ============================================================
# ХЕНДЛЕРИ (Handlers)
# ============================================================

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    """Старт — показуємо головне меню"""
    await message.answer(
        "👋 Вітаю в магазині!\n\nОберіть розділ в меню нижче 👇",
        reply_markup=get_main_menu_keyboard()
    )


@dp.message(Command("menu"))
async def cmd_menu(message: types.Message):
    """Показати головне меню (Reply keyboard)"""
    await message.answer("🏠 Головне меню:", reply_markup=get_main_menu_keyboard())


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Допомога"""
    text = (
        "ℹ️ <b>Допомога</b>\n\n"
        "📋 <b>Каталог</b> — перегляд товарів по категоріях\n"
        "🛒 <b>Кошик</b> — ваші обрані товари\n"
        "👤 <b>Профіль</b> — інформація про акаунт\n"
        "⚙️ <b>Налаштування</b> — сповіщення, мова, тема\n\n"
        "Команди:\n"
        "/start — початок роботи\n"
        "/menu — головне меню\n"
        "/cart — перегляд кошика\n"
        "/help — ця довідка"
    )
    await message.answer(text, parse_mode="HTML", reply_markup=get_main_menu_keyboard())


@dp.message(Command("cart"))
async def cmd_cart(message: types.Message):
    """Швидкий перегляд кошика"""
    await show_cart(message)


# --- Обробка Reply-кнопок (текстових) ---

@dp.message(F.text == "📋 Каталог")
async def btn_catalog(message: types.Message):
    await message.answer(
        "📋 <b>Каталог товарів</b>\n\nОберіть категорію:",
        parse_mode="HTML",
        reply_markup=get_catalog_keyboard()
    )


@dp.message(F.text == "🛒 Кошик")
async def btn_cart(message: types.Message):
    await show_cart(message)


@dp.message(F.text == "👤 Профіль")
async def btn_profile(message: types.Message):
    user = message.from_user
    cart_count = len(get_cart(user.id))
    total = get_cart_total(user.id)

    text = (
        f"👤 <b>Профіль</b>\n\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"👤 Ім'я: {user.full_name}\n"
        f"📱 Username: @{user.username or 'немає'}\n"
        f"🛒 Товарів у кошику: {cart_count}\n"
        f"💰 Сума: {total:,} ₴"
    )
    await message.answer(text, parse_mode="HTML")


@dp.message(F.text == "⚙️ Налаштування")
async def btn_settings(message: types.Message):
    await message.answer(
        "⚙️ <b>Налаштування</b>\n\nОберіть параметр:",
        parse_mode="HTML",
        reply_markup=get_settings_keyboard()
    )


@dp.message(F.text == "ℹ️ Допомога")
async def btn_help(message: types.Message):
    await cmd_help(message)


# --- Callback-хендлери (Inline кнопки) ---

@dp.callback_query(F.data == "nav:main")
async def nav_main(callback: types.CallbackQuery):
    """Повернення в головне меню"""
    await callback.message.edit_text(
        "🏠 <b>Головне меню</b>\n\nОберіть розділ:",
        parse_mode="HTML",
        reply_markup=get_main_menu_keyboard()  # Тут Reply keyboard не спрацює в edit_text
    )
    # Для inline меню краще надсилати нове повідомлення:
    # await callback.message.answer(..., reply_markup=get_main_menu_keyboard())
    # await callback.message.delete()
    await callback.answer()


@dp.callback_query(F.data == "nav:catalog")
async def nav_catalog(callback: types.CallbackQuery):
    """Повернення до каталогу"""
    await callback.message.edit_text(
        "📋 <b>Каталог товарів</b>\n\nОберіть категорію:",
        parse_mode="HTML",
        reply_markup=get_catalog_keyboard()
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("cat:"))
async def show_category(callback: types.CallbackQuery):
    """Показ товарів категорії"""
    category = callback.data.split(":")[1]
    products = CATALOG.get(category, [])

    if not products:
        await callback.answer("Категорія порожня", show_alert=True)
        return

    builder = InlineKeyboardBuilder()
    for prod in products:
        builder.button(
            text=f"{prod['name']} — {prod['price']:,} ₴",
            callback_data=f"prod:view:{prod['id']}"
        )
    builder.button(text="🔙 Назад", callback_data="nav:catalog")
    builder.adjust(1)

    cat_names = {
        "smartphones": "📱 Смартфони",
        "laptops": "💻 Ноутбуки",
        "audio": "🎧 Аудіо",
        "games": "🎮 Ігри",
    }

    await callback.message.edit_text(
        f"{cat_names.get(category, category)}\n\nОберіть товар:",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("prod:view:"))
async def view_product(callback: types.CallbackQuery):
    """Перегляд товару"""
    product_id = callback.data.split(":")[2]

    # Знаходимо товар
    product = None
    for cat_products in CATALOG.values():
        for p in cat_products:
            if p["id"] == product_id:
                product = p
                break

    if not product:
        await callback.answer("Товар не знайдено", show_alert=True)
        return

    text = (
        f"📦 <b>{product['name']}</b>\n\n"
        f"💰 Ціна: <b>{product['price']:,} ₴</b>\n"
        f"📝 {product['desc']}"
    )

    await callback.message.edit_text(
        text,
        parse_mode="HTML",
        reply_markup=get_product_keyboard(product_id)
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("cart:add:"))
async def add_to_cart_handler(callback: types.CallbackQuery):
    """Додавання в кошик"""
    product_id = callback.data.split(":")[2]

    product = None
    for cat_products in CATALOG.values():
        for p in cat_products:
            if p["id"] == product_id:
                product = p
                break

    if not product:
        await callback.answer("Товар не знайдено", show_alert=True)
        return

    add_to_cart(callback.from_user.id, product)
    await callback.answer(f"✅ {product['name']} додано в кошик!", show_alert=True)


@dp.callback_query(F.data.startswith("prod:details:"))
async def product_details(callback: types.CallbackQuery):
    """Деталі товару (показує алерт)"""
    product_id = callback.data.split(":")[2]

    product = None
    for cat_products in CATALOG.values():
        for p in cat_products:
            if p["id"] == product_id:
                product = p
                break

    if product:
        await callback.answer(
            f"📦 {product['name']}\n💰 {product['price']:,} ₴\n📝 {product['desc']}",
            show_alert=True
        )


# --- Кошик ---

async def show_cart(message_or_callback: types.Message | types.CallbackQuery):
    """Показ кошика"""
    user_id = message_or_callback.from_user.id
    cart = get_cart(user_id)

    if not cart:
        text = "🛒 <b>Кошик порожній</b>\n\nДодайте товари з каталогу!"
        markup = InlineKeyboardBuilder()
        markup.button(text="📋 До каталогу", callback_data="nav:catalog")
        markup.adjust(1)
    else:
        lines = ["🛒 <b>Ваш кошик</b>\n"]
        for i, item in enumerate(cart, 1):
            subtotal = item["price"] * item["qty"]
            lines.append(
                f"{i}. {item['name']}\n"
                f"   {item['price']:,} ₴ × {item['qty']} = <b>{subtotal:,} ₴</b>"
            )
        lines.append(f"\n💰 <b>Разом: {get_cart_total(user_id):,} ₴</b>")

        text = "\n".join(lines)

        markup = InlineKeyboardBuilder()
        for item in cart:
            markup.button(
                text=f"🗑 Видалити {item['name']}",
                callback_data=f"cart:remove:{item['id']}"
            )
        markup.button(text="✅ Оформити замовлення", callback_data="cart:checkout")
        markup.button(text="🔙 Продовжити покупки", callback_data="nav:catalog")
        markup.adjust(1)

    if isinstance(message_or_callback, types.CallbackQuery):
        await message_or_callback.message.edit_text(
            text, parse_mode="HTML", reply_markup=markup.as_markup()
        )
        await message_or_callback.answer()
    else:
        await message_or_callback.answer(
            text, parse_mode="HTML", reply_markup=markup.as_markup()
        )


@dp.callback_query(F.data.startswith("cart:remove:"))
async def remove_from_cart_handler(callback: types.CallbackQuery):
    """Видалення з кошика"""
    product_id = callback.data.split(":")[2]
    remove_from_cart(callback.from_user.id, product_id)
    await callback.answer("🗑 Товар видалено з кошика")
    await show_cart(callback)


@dp.callback_query(F.data == "cart:checkout")
async def checkout(callback: types.CallbackQuery):
    """Оформлення замовлення"""
    user_id = callback.from_user.id
    cart = get_cart(user_id)

    if not cart:
        await callback.answer("Кошик порожній", show_alert=True)
        return

    total = get_cart_total(user_id)
    items_text = "\n".join(f"• {item['name']} × {item['qty']}" for item in cart)

    # Тут була б інтеграція з платіжною системою
    text = (
        f"✅ <b>Замовлення оформлено!</b>\n\n"
        f"📦 Товари:\n{items_text}\n\n"
        f"💰 До оплати: <b>{total:,} ₴</b>\n\n"
        f"Дякуємо за покупку! 🎉"
    )

    user_carts[user_id] = []  # Очищуємо кошик

    markup = InlineKeyboardBuilder()
    markup.button(text="🏠 Головне меню", callback_data="nav:main")
    markup.button(text="📋 Каталог", callback_data="nav:catalog")
    markup.adjust(2)

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=markup.as_markup())
    await callback.answer("Замовлення успішно оформлено!", show_alert=True)


# --- Налаштування ---

@dp.callback_query(F.data.startswith("set:"))
async def settings_handler(callback: types.CallbackQuery):
    """Обробка налаштувань"""
    setting = callback.data.split(":")[1]

    responses = {
        "notifications": "🔔 Сповіщення: увімкнено/вимкнено (демо)",
        "language": "🌐 Мова: Українська / English (демо)",
        "theme": "🎨 Тема: Світла / Темна / Системна (демо)",
    }

    await callback.answer(responses.get(setting, "Налаштування"), show_alert=True)


# ============================================================
# ЗАПУСК
# ============================================================

async def main():
    # Видаляємо вебхук, якщо був (для polling)
    await bot.delete_webhook(drop_pending_updates=True)

    logger.info("Бот запущено! Натисніть Ctrl+C для зупинки.")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот зупинено")