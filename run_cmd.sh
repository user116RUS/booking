#!/bin/bash

ssh localhost -p222
cd ~/danis.bot/bot_book
source venv/bin/activate
python3 manage.py $@
