#!/usr/bin/env python3
"""
Скрипт для быстрой проверки конфигурации Telegram-бота (без базы данных).

Что делает скрипт:
- Проверяет наличие обязательных переменных окружения (.env)
- Валидирует формат `WEBHOOK_URL` и `CHANNEL_ID`
- Проверяет валидность `BOT_TOKEN` через запрос `getMe`
"""

import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot


# Загружаем переменные окружения из .env
load_dotenv()


async def test_environment() -> bool:
    """
    Проверка обязательных переменных окружения и их базовой валидности.

    Returns:
        bool: True, если все переменные корректны; иначе False.
    """
    print("🔍 Проверка переменных окружения...")

    required_vars = [
        "BOT_TOKEN",
        "WEBHOOK_URL",
        "CHANNEL_ID",
    ]

    all_good = True

    for var in required_vars:
        value = os.getenv(var)
        if not value:
            print(f"❌ {var}: не настроен")
            all_good = False
        else:
            print(f"✅ {var}: настроен")

    # Дополнительные проверки форматов
    webhook_url = os.getenv("WEBHOOK_URL", "")
    if not webhook_url.startswith("https://"):
        print("⚠️  WEBHOOK_URL должен начинаться с https://")
        all_good = False

    channel_id = os.getenv("CHANNEL_ID", "")
    if not (channel_id.startswith("@") or channel_id.startswith("-100")):
        print("⚠️  CHANNEL_ID должен начинаться с '@' (username канала) или '-100' (ID канала)")
        all_good = False

    return all_good


async def test_bot_token() -> bool:
    """
    Проверяет валидность токена бота через вызов getMe.

    Returns:
        bool: True, если токен валиден; иначе False.
    """
    print("🔍 Проверка токена бота (getMe)...")
    bot_token = os.getenv("BOT_TOKEN", "")

    try:
        bot = Bot(token=bot_token)
        me = await bot.get_me()
        print(f"✅ Токен валиден. Бот: @{me.username} (id={me.id})")
        await bot.session.close()
        return True
    except Exception as e:
        print(f"❌ Ошибка проверки токена: {e}")
        try:
            # Попытка корректно закрыть сессию, если она была создана
            await bot.session.close()  # type: ignore[name-defined]
        except Exception:
            pass
        return False


async def main() -> None:
    """
    Точка входа: выполняет проверки окружения и токена.
    """
    print("🧪 Тестирование Telegram Bot (без базы данных)...")
    print("=" * 50)

    env_ok = await test_environment()
    print()

    if not env_ok:
        print("⚠️  Некоторые переменные окружения не настроены или заданы неверно")
        print("   Отредактируйте .env файл и запустите тест снова")
        return

    token_ok = await test_bot_token()
    print()

    if token_ok:
        print("🎉 Все тесты пройдены успешно!")
        print("   Бот готов к работе")
    else:
        print("❌ Некоторые тесты не пройдены")
        print("   Проверьте значение BOT_TOKEN и сетевое подключение")


if __name__ == "__main__":
    asyncio.run(asyncio.sleep(0))  # гарантируем наличие цикла событий на некоторых платформах
    asyncio.run(main())
