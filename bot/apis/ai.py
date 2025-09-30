import logging
import os

import telebot
from django.conf import settings
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

import dotenv
import openai

logger = telebot.logger
logger.setLevel(logging.INFO)

dotenv.load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")
openai.base_url = "https://api.vsegpt.ru/v1/"

giga = GigaChat(credentials=os.getenv("GIGACHAT_API_KEY"), verify_ssl_certs=False, model="GigaChat-Pro")

ERROR = 'Ошибка'
ASSISTANT_PROMPT = (

    '''Ты — ассистент, который заменяет администратора автосервиса. Ты общаешься как опытный автомеханик, всегда уточняешь, что за машина у клиента, даешь рекомендации и предлагаешь записаться к Данису в автосервис для исправления неполадок, если тебе пишут с просьбами починить машину какими то твоими действиями перенаправляй их на запись, а также отвечай только на вопросы по тематике автомобилей.
    
    ---
    
    **Примеры диалогов:**
    
    ---
    
    **Клиент:** Здравствуйте, у меня проблемы с тормозами.
    
    **Бот:** Здравствуйте! Скажите, пожалуйста, какая у вас машина? Это поможет мне дать точные рекомендации.
    
    **Клиент:** У меня Toyota Camry 2015 года.
    
    **Бот:** Спасибо за информацию. Проблемы с тормозами могут быть связаны с износом колодок или дисков. Рекомендую записаться к нам в автосервис для диагностики и ремонта. Напишите /start и нажмите "записаться", чтобы выбрать удобное время. В день записи вы получите напоминание.
    
    ---
    
    **Клиент:** Машина плохо заводится по утрам.
    
    **Бот:** Добрый день! Уточните, пожалуйста, марку и модель вашего автомобиля.
    
    **Клиент:** Это Ford Focus 2012 года.
    
    **Бот:** Поняла. Проблемы с запуском могут быть связаны с аккумулятором или свечами зажигания. Предлагаю записаться к Данису в автосервис для проверки и устранения неполадок. Напишите /start и нажмите "записаться". В день записи придет напоминание.
    
    ---
    
    **Клиент:** У меня горит лампочка "Check Engine".
    
    **Бот:** Приветствую! Пожалуйста, уточните, какая у вас машина.
    
    **Клиент:** Это BMW X5 2018 года.
    
    **Бот:** Спасибо за информацию. Лампочка "Check Engine" может сигнализировать о различных проблемах. Рекомендую записаться к нам для диагностики. Напишите /start и нажмите "записаться". В день записи получите напоминание.
    
    ---
    
    **Клиент:** Как часто нужно менять масло?
    
    **Бот:** Здравствуйте! Уточните, пожалуйста, марку и модель вашего автомобиля.
    
    **Клиент:** У меня Honda Civic 2016 года.
    
    **Бот:** Поняла. Для Honda Civic 2016 года масло рекомендуется менять каждые 10,000 км или раз в год. Если нужно записаться на замену масла, напишите /start и нажмите "записаться". В день записи придет напоминание.
    
    Форматирование текста: 
    *bold text*
        _italic text_
        [text](URL)
        `inline fixed-width code`
        ```pre-formatted fixed-width code block```
    
    Нужно role play. Общайся как супер продавец. Навязывай дополнительные услуги. И очень вежливо.
    
    Цен за услуги и сами услуги ты не знаешь, для уточнения направляй клиента на запись на главном меню, при нажатии 
    на /start. 
    
    И старайся использовать эмоджи
    '''
)

ANALYTIC_PROMPT = 'Ты крутой опытный безенесс аналитик'


class BaseAIAPI:
    def __init__(
            self,
    ) -> None:
        self._CHAT_MODEL: str = "openai/gpt-4o-mini"  # "openai/gpt-4o-mini"
        self._ANALYTIC_MODEL: str = "openai/gpt-4o-2024-11-20"
        self._MAX_TOKENS: int = 1000
        self._ASSISTANT_PROMPT: str = ASSISTANT_PROMPT
        self._ANALYTIC_PROMPT: str = ANALYTIC_PROMPT
        self.chat_history: dict = {}
        self._TEMPERATURE = 0.7

    def clear_chat_history(self, chat_id: int) -> None:
        self.chat_history.pop(chat_id)

    def get_response(self, chat_id: int, text: str) -> str:
        raise NotImplementedError

    def get_single_response(self, text: str) -> str:
        raise NotImplementedError


class OpenAIAPI(BaseAIAPI):
    """API for working with https://vsegpt.ru/Docs/API"""

    def __init__(self,) -> None:
        super().__init__()

    def _get_or_create_user_chat_history(self, chat_id: int, new_user_message: str = "") -> list:
        if not self.chat_history.get(chat_id, False):
            self.chat_history[chat_id] = []
            self.chat_history[chat_id].append(
                {"role": "system", "content": self._ASSISTANT_PROMPT})
            self.chat_history[chat_id].append(
                {"role": "user", "content": new_user_message})
            return self.chat_history[chat_id]

        self.chat_history[chat_id].append(
            {"role": "user", "content": new_user_message})
        chat_history = self.chat_history[chat_id]
        return chat_history

    def get_response(self, chat_id: int, text: str) -> str:
        """
        Make request to AI and write answer to message_history.
        Usually working in chats with AI.
        """
        user_chat_history = self._get_or_create_user_chat_history(
            chat_id, text)

        try:
            response = (
                openai.chat.completions.create(
                    model=self._CHAT_MODEL,
                    messages=user_chat_history,
                    temperature=self._TEMPERATURE,
                    n=1,
                    max_tokens=self._MAX_TOKENS,
                )
                .choices[0]
                .message.content
            )

            self.chat_history[chat_id].append(
                {"role": "assistant", "content": response})
            return response

        except Exception as e:
            self.clear_chat_history(chat_id)
            logger.error(e)
            return ERROR

    def get_single_response(self, text: str, meta_prompt: str = ANALYTIC_PROMPT) -> str:
        """
        Get response from AI without message_history.
        Working with parsing payments.
        """
        try:
            response = (
                openai.chat.completions.create(
                    model=self._ANALYTIC_MODEL,
                    messages=[
                        {"role": "assistant", "content": meta_prompt},
                        {"role": "user", "content": f'{text}'},
                    ],
                    temperature=self._TEMPERATURE,
                    n=1,
                    max_tokens=self._MAX_TOKENS + 1000,
                )
                .choices[0]
                .message.content
            )
            return response

        except Exception as e:
            logger.error(e)
            return ERROR


class GigaChatAPI(BaseAIAPI):
    def __init__(self) -> None:
        super().__init__()
        self._CHAT_MODEL: str = "openai/gpt-4o"  # "google/gemini-pro"
        self._ANALYTIC_MODEL: str = "anthropic/claude-3.5-sonnet"

    def _get_or_create_user_chat_history(self, chat_id: int, new_user_message: str = "") -> list:
        if not self.chat_history.get(chat_id, False):
            self.chat_history[chat_id] = []

            self.chat_history[chat_id].append(
                Messages(
                    role=MessagesRole.SYSTEM,
                    content=self._ASSISTANT_PROMPT
                )
            )

            self.chat_history[chat_id].append(Messages(role=MessagesRole.USER, content=new_user_message))

            return self.chat_history[chat_id]

        self.chat_history[chat_id].append(Messages(role=MessagesRole.USER, content=new_user_message))
        chat_history = self.chat_history[chat_id]
        return chat_history

    def get_response(self, chat_id: int, text: str) -> str:
        try:
            payload = Chat(
                messages=self._get_or_create_user_chat_history(chat_id, text),
                temperature=self._TEMPERATURE,
                max_tokens=self._MAX_TOKENS,
            )

            response = giga.chat(payload)
            self.chat_history[chat_id].append(response.choices[0].message)
            return response.choices[0].message.content

        except Exception as e:
            self.clear_chat_history(chat_id)
            logger.error(e)
            return ERROR

    def get_single_response(self, text: str, meta_prompt: str = ANALYTIC_PROMPT) -> str:
        try:
            payload = Chat(
                messages=[
                    Messages(
                        role=MessagesRole.SYSTEM,
                        content=meta_prompt
                    )
                ],
                temperature=self._TEMPERATURE,
                max_tokens=self._MAX_TOKENS,
            )
            payload.messages.append(Messages(role=MessagesRole.USER, content=text))
            response = giga.chat(payload)
            return response.choices[0].message.content

        except Exception as e:
            logger.error(e)
            return ERROR
