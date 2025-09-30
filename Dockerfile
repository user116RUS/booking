FROM python:3.12

WORKDIR /app

RUN pip install gunicorn==20.1.0

COPY . /app/

RUN pip install -r requirements.txt --no-cache-dir

RUN python3 manage.py makemigrations

CMD ["gunicorn", "main.wsgi:application", "--bind", "8000:8000"]
