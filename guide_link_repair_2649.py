"""Authorized one-time English guide update; preserves caption and message identity."""
import json
from pathlib import Path
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.error import BadRequest

CHAT_ID = -1002725606859
THREAD_ID = 2
MESSAGE_ID = 2649
URL = 'https://telegra.ph/Practical-Indicator-Guide--JOHAALETRADER-12-01'
LABEL = '📚 View indicator guide'

async def repair(application, data_dir, log):
    marker = Path(data_dir) / 'guide-en-2649-media-link-fixed.json'
    if marker.exists():
        return
    try:
        chat = await application.bot.get_chat(CHAT_ID)
        if chat.id != CHAT_ID or chat.type != 'supergroup' or not chat.is_forum:
            raise ValueError('English VIP identity mismatch; nothing edited')
        markup = InlineKeyboardMarkup([[InlineKeyboardButton(LABEL, url=URL)]])
        # Updating the button also returns the current message, so its exact
        # caption/entities can be preserved when replacing only the photo.
        try:
            result = await application.bot.edit_message_reply_markup(
                chat_id=CHAT_ID, message_id=MESSAGE_ID, reply_markup=markup)
        except BadRequest as exc:
            if 'message is not modified' not in str(exc).lower():
                raise
            # No getMessage endpoint: obtain the current message by applying an
            # equivalent, temporary button label, then restore it in editMedia.
            alternate = InlineKeyboardMarkup([[InlineKeyboardButton('📚 Read indicator guide', url=URL)]])
            result = await application.bot.edit_message_reply_markup(
                chat_id=CHAT_ID, message_id=MESSAGE_ID, reply_markup=alternate)
        if (result.chat.id != CHAT_ID or result.message_id != MESSAGE_ID
                or result.message_thread_id != THREAD_ID or not result.photo):
            raise ValueError('Unexpected Telegram response; photo not edited')
        with (Path(__file__).parent / 'guide_cover_en.jpg').open('rb') as photo:
            edited = await application.bot.edit_message_media(
                chat_id=CHAT_ID, message_id=MESSAGE_ID,
                media=InputMediaPhoto(media=photo, caption=result.caption,
                                      caption_entities=result.caption_entities),
                reply_markup=markup)
        if (edited.chat.id != CHAT_ID or edited.message_id != MESSAGE_ID
                or edited.message_thread_id != THREAD_ID or edited.reply_markup != markup
                or edited.caption != result.caption):
            raise ValueError('English guide edit response not confirmed')
        marker.parent.mkdir(parents=True, exist_ok=True)
        temporary = marker.with_suffix('.tmp')
        temporary.write_text(json.dumps({'chat_id': CHAT_ID, 'thread_id': THREAD_ID,
            'message_id': MESSAGE_ID, 'url': URL,
            'verified_by': 'Telegram editMessageReplyMarkup response'}))
        temporary.replace(marker)
        log.info('GUIDE EN 2649 LINK VERIFIED | English photo and link; caption preserved | %s', URL)
    except Exception as exc:
        log.warning('GUIDE EN 2649 LINK NOT CONFIRMED | %s', exc)
