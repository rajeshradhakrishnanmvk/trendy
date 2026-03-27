# Personal Books App

A small Flask + SQLite web app to manage your personal book collection.

## Features

- Add books
- Edit books
- Delete books
- Search by title, author, or genre
- Track reading status
- Store rating and notes
- Includes basic automated tests

## Run locally

```bash
cd books-app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Run tests

```bash
source .venv/bin/activate
python -m unittest discover -s tests -v
```
