"""Authorized media-only repair of the existing English VIP hammer lesson."""
import json
from pathlib import Path
from telegram import InputMediaPhoto

CHAT_ID = -1002725606859
THREAD_ID = 2
MESSAGE_ID = 2666
# Exact plain-text caption verified in Telegram before this targeted edit.
CAPTION = ('👤 Nombre: Postjoha\n\n📚 Candlestick Pattern: Hammer\n\n'
    'Small body and long lower wick. Following a decline, it indicates rejection of lower prices.\n\n'
    'Its presence alone does not provide confirmation of a trend reversal. Consider the context and subsequent price movements.\n\n'
    'Illustrative example.\nJohanna Alegría | JOHAALETRADER')

async def repair(application, data_dir, log):
    marker = Path(data_dir) / 'hammer-en-2666-compact-v1.json'
    if marker.exists():
        return
    try:
        chat = await application.bot.get_chat(CHAT_ID)
        if chat.id != CHAT_ID or chat.type != 'supergroup' or not chat.is_forum:
            raise ValueError('English VIP identity mismatch')
        with (Path(__file__).parent / 'hammer_compact_en.jpg').open('rb') as photo:
            result = await application.bot.edit_message_media(
                chat_id=CHAT_ID, message_id=MESSAGE_ID,
                media=InputMediaPhoto(media=photo, caption=CAPTION),
                read_timeout=60, write_timeout=60)
        if (result.chat.id != CHAT_ID or result.message_id != MESSAGE_ID
                or result.message_thread_id != THREAD_ID
                or result.caption != CAPTION or not result.photo):
            raise ValueError('English hammer edit response not confirmed')
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps({'status':'verified','message_id':MESSAGE_ID,'chat_id':CHAT_ID}))
        log.info('HAMMER EN 2666 VERIFIED | compact English image; caption preserved')
    except Exception as exc:
        log.warning('HAMMER EN 2666 NOT CONFIRMED | %s', type(exc).__name__)
