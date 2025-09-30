# telegram_ai
Telegram bot with ai chat

1. clone repo 
2. create and activate venv
3. create .env file with 
    ```python3
    BOT_TOKEN='token'
    OPENAI_API_KEY='token'
    SECRET_KEY='token'
    OWNER_ID='telegram_id'
    HOOK='hook'
    ```
4. install requirements `pip install -r requirements.txt`
5. `ngrok http 8000` link to HOOK in .env
6. `python manage.py makemigrations`
7. `python manage.py migrate`
8. `python manage.py createsuperuser`
9. `python manage.py runserver`
10. 127.0.0.1:8000/bot/  - setting webhook
11. ADMIN 127.0.0.1:8000/admin/

Задачи:

1. CI/CD
2. Ограничение по запросам к ai: У админа на аналитику, у пользователей на общение с ботом(Или модельку поменять)
3. pre-commit Настроить линтер https://habr.com/ru/companies/dataart/articles/318776/
4. booking/create_booking разбить на несколько функций
5. 

