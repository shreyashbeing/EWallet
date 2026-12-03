# NovaWallet — E-Wallet Management System

A responsive Flask + SQLite prototype for a Software Engineering college mini-project. It uses **simulated payments only**; no bank, UPI, card network or payment gateway is connected.

## Demo credentials

| Role | Email | Password |
|---|---|---|
| User | `user@demo.com` | `user123` |
| Admin | `admin@demo.com` | `admin123` |
| Recipient demo | `aarav@demo.com` | `aarav123` |
| Recipient demo | `priya@demo.com` | `priya123` |

Demo data is inserted automatically when the database is first created.

## Run locally

Requires Python 3.10+.

```bash
cd E-Wallet-Management-System
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

On Windows, you can alternatively double-click `run.bat`.

## Features

- Registration and login with Werkzeug password hashing
- User dashboard, wallet balance and recent activity
- Simulated add-money and withdrawal flows
- User-to-user transfers with balance checks and atomic SQLite updates
- Transaction search and filters
- PDF transaction receipts
- Profile editing and password change
- Admin dashboard, user list, transaction monitoring and account activation/deactivation
- Responsive sidebar navigation and mobile layout

## Project structure

```text
E-Wallet-Management-System/
├── app.py
├── requirements.txt
├── run.bat
├── README.md
├── wallet.db              # created automatically on first run
├── templates/             # Jinja HTML templates
├── static/css/style.css
├── static/js/app.js
└── docs/
    ├── PROJECT_DOCUMENTATION.md
    ├── use-case-diagram.mmd
    ├── dfd-level-0.mmd
    ├── dfd-level-1.mmd
    └── er-diagram.mmd
```

## Notes for demonstration

1. Sign in as the demo user.
2. Add a small amount using the simulated top-up form.
3. Send money to `aarav@demo.com` or `priya@demo.com`.
4. Show the updated balance and transaction history; download a receipt.
5. Sign out and sign in as admin to monitor transactions and toggle a demo account.

## Security and prototype limitations

Passwords are stored as salted password hashes, SQL values are parameterized, and wallet transfers are committed in a single database transaction. This is an educational prototype, not production-ready financial software. Before production use, add CSRF protection, rate limiting, email verification, audit logging, stricter session/secret management, decimal integer-paise money storage, robust concurrency controls, automated backups, HTTPS and independent security review. The built-in development server and `debug=True` must not be used in production.
