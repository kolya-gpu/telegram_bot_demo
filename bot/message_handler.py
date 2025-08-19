"""
MessageHandler - Обработчик сообщений для Telegram бота

Этот класс отвечает за:
- Пересылку сообщений от пользователей в канал
- Обработку различных типов контента (текст, фото, видео, документы, аудио, голосовые)
- Логирование ответов в канале (без пересылки пользователям, так как нет базы данных)

Автор: Николай Почернин/Коля П
Версия: 2.0 (без базы данных)
"""

import logging
from typing import Union
from aiogram import Bot
from aiogram.types import Message, ContentType

logger = logging.getLogger(__name__)


class MessageHandler:
    """
    Класс для обработки сообщений Telegram бота
    
    Обрабатывает входящие сообщения от пользователей и пересылает их в указанный канал.
    Поддерживает все основные типы контента Telegram.
    """
    
    def __init__(self, bot: Bot, channel_id: str):
        """
        Инициализация обработчика сообщений
        
        Args:
            bot: Экземпляр бота для отправки сообщений
            channel_id: ID или username канала для пересылки сообщений
        """
        self.bot = bot
        self.channel_id = channel_id
    
    async def handle_user_message(self, message: Message):
        """
        Обработка сообщения от пользователя
        
        Пересылает сообщение в канал и отправляет пользователю подтверждение.
        Поддерживает все типы контента: текст, фото, видео, документы, аудио, голосовые.
        
        Args:
            message: Сообщение от пользователя
        """
        try:
            # Пересылаем сообщение в канал
            channel_message = await self._forward_to_channel(message)
            
            if channel_message:
                # Сообщение успешно переслано
                await message.answer("Ваше сообщение отправлено в канал!")
                logger.info(f"Сообщение от пользователя {message.from_user.id} переслано в канал")
            else:
                # Ошибка при пересылке
                await message.answer("Не удалось отправить сообщение в канал")
                
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения пользователя: {e}")
            await message.answer("Произошла ошибка при обработке вашего сообщения")
    
    async def _forward_to_channel(self, message: Message) -> Union[Message, None]:
        """
        Пересылка сообщения в канал
        
        Обрабатывает различные типы контента и пересылает их в канал с пометкой
        от какого пользователя пришло сообщение.
        
        Args:
            message: Сообщение для пересылки
            
        Returns:
            Message: Объект сообщения в канале или None при ошибке
        """
        try:
            content_type = message.content_type
            
            # Обработка текстовых сообщений
            if content_type == ContentType.TEXT:
                return await self.bot.send_message(
                    chat_id=self.channel_id,
                    text=f"👤 Сообщение от пользователя {message.from_user.first_name}:\n\n{message.text}"
                )
            
            # Обработка фотографий
            elif content_type == ContentType.PHOTO:
                caption = f"👤 Фото от пользователя {message.from_user.first_name}"
                if message.caption:
                    caption += f"\n\n{message.caption}"
                
                return await self.bot.send_photo(
                    chat_id=self.channel_id,
                    photo=message.photo[-1].file_id,  # Берем фото с максимальным разрешением
                    caption=caption
                )
            
            # Обработка видео
            elif content_type == ContentType.VIDEO:
                caption = f"👤 Видео от пользователя {message.from_user.first_name}"
                if message.caption:
                    caption += f"\n\n{message.caption}"
                
                return await self.bot.send_video(
                    chat_id=self.channel_id,
                    video=message.video.file_id,
                    caption=caption
                )
            
            # Обработка документов
            elif content_type == ContentType.DOCUMENT:
                caption = f"👤 Документ от пользователя {message.from_user.first_name}"
                if message.caption:
                    caption += f"\n\n{message.caption}"
                
                return await self.bot.send_document(
                    chat_id=self.channel_id,
                    document=message.document.file_id,
                    caption=caption
                )
            
            # Обработка голосовых сообщений
            elif content_type == ContentType.VOICE:
                return await self.bot.send_voice(
                    chat_id=self.channel_id,
                    voice=message.voice.file_id,
                    caption=f"👤 Голосовое сообщение от пользователя {message.from_user.first_name}"
                )
            
            # Обработка аудио файлов
            elif content_type == ContentType.AUDIO:
                caption = f"👤 Аудио от пользователя {message.from_user.first_name}"
                if message.caption:
                    caption += f"\n\n{message.caption}"
                
                return await self.bot.send_audio(
                    chat_id=self.channel_id,
                    audio=message.audio.file_id,
                    caption=caption
                )
            
            # Обработка неподдерживаемых типов контента
            else:
                return await self.bot.send_message(
                    chat_id=self.channel_id,
                    text=f"👤 Неподдерживаемый тип контента от пользователя {message.from_user.first_name}"
                )
                
        except Exception as e:
            logger.error(f"Ошибка при пересылке в канал: {e}")
            return None
    
    async def handle_channel_reply(self, message: Message):
        """
        Обработка ответа в канале
        
        ВНИМАНИЕ: Без базы данных мы не можем определить, какому пользователю
        пересылать ответ из канала. Поэтому функция только логирует получение ответа.
        
        Args:
            message: Ответ в канале
        """
        try:
            if not message.reply_to_message:
                # Если это не ответ на другое сообщение, игнорируем
                return
            
            # Без базы данных мы не можем определить, какому пользователю пересылать ответ
            # Поэтому просто логируем получение ответа
            logger.info(f"Получен ответ в канале на сообщение {message.reply_to_message.message_id}")
            
        except Exception as e:
            logger.error(f"Ошибка при обработке ответа из канала: {e}")
