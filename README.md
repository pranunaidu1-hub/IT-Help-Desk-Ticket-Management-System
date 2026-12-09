# IT Help Desk Ticket Management System

A desktop-based IT support ticket application built with **Python only**. It uses Tkinter for the graphical interface and SQLite for local data storage.

## Features

- Employee registration and login
- Administrator login
- Create and view support tickets
- Ticket categories and priority levels
- Admin assignment and status updates
- Resolution notes
- Search tickets
- Ticket status summary
- Password hashing with PBKDF2-HMAC-SHA256

## Technology

- Python 3.9+
- Tkinter (Python standard library)
- SQLite (Python standard library)

No Flask, HTML, CSS, JavaScript, or external database server is required.

## Run the application

1. Install Python 3.9 or newer.
2. Clone or download this repository.
3. Open a terminal in the project folder.
4. Run:

```bash
python main.py
```

The SQLite database file `helpdesk.db` is created automatically on first launch.

## First-time administrator login

- Username: `admin`
- Password: `Admin@12345`

**Important:** This is a demo account for local practice. Change or replace the default credentials before using the application with real data. Do not expose real employee or ticket information in a public repository.

Employees can create their own accounts from the login screen. Employee accounts can create and view their own tickets. The administrator can view and manage all tickets.

## Project structure

```text
IT-Help-Desk-Ticket-Management-System/
├── main.py       # Tkinter user interface
├── database.py   # SQLite database and data operations
├── README.md     # Project documentation
├── requirements.txt
├── .gitignore
└── helpdesk.db   # Generated automatically; not committed
```

## Learning concepts demonstrated

Python functions, modules, object-oriented programming, Tkinter GUI, SQLite CRUD operations, input validation, exception handling, and password hashing.

## Future improvements

- Ticket attachments
- Email notifications
- Export reports to CSV
- Password reset and admin-managed user accounts
- Automated unit tests
