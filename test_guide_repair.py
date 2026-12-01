import asyncio,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock
from dataclasses import dataclass
@dataclass
class Button:
 text:str
 url:str
@dataclass
class Markup:
 inline_keyboard:list
class Media:
 def __init__(self,**kwargs):self.__dict__.update(kwargs)
class BadRequest(Exception):pass
sys.modules['telegram']=SimpleNamespace(InlineKeyboardButton=Button,InlineKeyboardMarkup=Markup,InputMediaPhoto=Media)
sys.modules['telegram.error']=SimpleNamespace(BadRequest=BadRequest)
import guide_link_repair_2649 as m
class RepairTests(unittest.TestCase):
 def test_preserves_caption_and_target_and_only_once(self):
  with tempfile.TemporaryDirectory() as d:
   markup=Markup([[Button(m.LABEL,m.URL)]])
   before=SimpleNamespace(chat=SimpleNamespace(id=m.CHAT_ID),message_id=m.MESSAGE_ID,message_thread_id=2,photo=[1],caption='Existing English caption 💜',caption_entities=('bold-entity',),reply_markup=markup)
   after=SimpleNamespace(**before.__dict__)
   bot=SimpleNamespace(get_chat=AsyncMock(return_value=SimpleNamespace(id=m.CHAT_ID,type='supergroup',is_forum=True)),edit_message_reply_markup=AsyncMock(return_value=before),edit_message_media=AsyncMock(return_value=after))
   app=SimpleNamespace(bot=bot);log=SimpleNamespace(info=lambda *a:None,warning=lambda *a:None)
   asyncio.run(m.repair(app,d,log));asyncio.run(m.repair(app,d,log))
   self.assertEqual(bot.edit_message_media.call_count,1)
   kw=bot.edit_message_media.call_args.kwargs
   self.assertEqual((kw['chat_id'],kw['message_id']),(m.CHAT_ID,m.MESSAGE_ID))
   self.assertEqual(kw['media'].caption,before.caption)
   self.assertEqual(kw['media'].caption_entities,before.caption_entities)
   self.assertEqual(kw['reply_markup'],markup)
 def test_wrong_topic_does_not_change_photo(self):
  with tempfile.TemporaryDirectory() as d:
   bot=SimpleNamespace(get_chat=AsyncMock(return_value=SimpleNamespace(id=m.CHAT_ID,type='supergroup',is_forum=True)),edit_message_reply_markup=AsyncMock(return_value=SimpleNamespace(chat=SimpleNamespace(id=m.CHAT_ID),message_id=m.MESSAGE_ID,message_thread_id=99)),edit_message_media=AsyncMock())
   asyncio.run(m.repair(SimpleNamespace(bot=bot),d,SimpleNamespace(info=lambda *a:None,warning=lambda *a:None)))
   bot.edit_message_media.assert_not_called();self.assertFalse(list(Path(d).glob('*.json')))
if __name__=='__main__':unittest.main()
