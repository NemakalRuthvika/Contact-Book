# Contact Book

A responsive contact-management web application built with Flask and SQLite.

## Features

- Add, view, edit, search, and delete contacts
- Store phone, email, address, and notes
- Persistent SQLite database
- Server-side validation and parameterized SQL
- Responsive interface for desktop and mobile
- Automated CRUD tests

## Run the project

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000/`.

## Run tests

```powershell
python -m pip install pytest
pytest
```

## Structure

```text
Contact Book/
├── app.py
├── requirements.txt
├── static/
│   └── style.css
├── templates/
│   ├── base.html
│   ├── detail.html
│   ├── form.html
│   └── index.html
└── tests/
    └── test_app.py
```
"# Contact-Book" 
