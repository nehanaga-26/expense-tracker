# Expense Tracker — Full Stack (Beginner Guide)

A simple **expense tracker** with **user authentication**, built for learning:

| Layer    | Technology        |
|----------|-------------------|
| Frontend | HTML, CSS, Vanilla JS |
| Backend  | Flask (Python)    |
| Database | SQLite            |

---

## Project structure

```
expense-tracker/
│
├── app.py              # Flask routes, sessions, API
├── database.py         # SQLite connection & table setup
├── requirements.txt    # Python packages to install
├── templates/          # HTML pages (Jinja2)
│   ├── base.html
│   ├── login.html
│   ├── signup.html
│   └── dashboard.html
├── static/
│   ├── css/style.css
│   └── js/
│       ├── theme.js
│       └── dashboard.js
├── expenses.db         # Created automatically on first run
└── README.md
```

---

## Quick start (localhost)

### 1. Open terminal in the project folder

**Windows (PowerShell):**

```powershell
cd C:\Users\nehan\OneDrive\Documents\expense-tracker
```

| Command | What it does |
|---------|----------------|
| `cd` | **C**hange **D**irectory — moves you into the project folder so commands run in the right place |

---

### 2. Create a virtual environment (recommended)

```powershell
python -m venv venv
```

| Part | Meaning |
|------|---------|
| `python` | Runs Python |
| `-m venv` | Runs the built-in **venv** module to create an isolated environment |
| `venv` | Folder name for the virtual environment |

**Activate it:**

```powershell
.\venv\Scripts\Activate.ps1
```

| Command | What it does |
|---------|----------------|
| `.\venv\Scripts\Activate.ps1` | Turns on the virtual env — your prompt usually shows `(venv)` |

> If PowerShell blocks scripts: run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then try again.

---

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

| Part | Meaning |
|------|---------|
| `pip` | Python’s package installer |
| `install` | Download and install packages |
| `-r requirements.txt` | Install every package listed in that file (Flask, Werkzeug) |

---

### 4. Run the app

```powershell
python app.py
```

| Part | Meaning |
|------|---------|
| `python app.py` | Starts Flask’s development server (default: http://127.0.0.1:5000) |

Open a browser: **http://127.0.0.1:5000**

| Term | Meaning |
|------|---------|
| `127.0.0.1` | “Localhost” — your own computer |
| `5000` | Port number Flask listens on |

**Stop the server:** press `Ctrl + C` in the terminal.

---

## Frontend / backend flow

```
Browser                    Flask (app.py)              SQLite (expenses.db)
   |                              |                              |
   |  GET /login                  |                              |
   |----------------------------->|  render login.html           |
   |<-----------------------------|                              |
   |                              |                              |
   |  POST /login (form)          |  check password, set session |
   |----------------------------->|------------------------------>|
   |  redirect /dashboard         |                              |
   |<-----------------------------|                              |
   |                              |                              |
   |  GET /dashboard              |  session has user_id?        |
   |----------------------------->|  render dashboard.html       |
   |<-----------------------------|                              |
   |                              |                              |
   |  fetch GET /api/expenses     |  query WHERE user_id = ?     |
   |----------------------------->|------------------------------>|
   |  JSON { expenses, total }    |                              |
   |<-----------------------------|                              |
```

1. **Browser** asks for a page or API data.
2. **Flask** runs the matching route function.
3. **SQLite** stores/reads data when needed.
4. Flask sends back **HTML** (pages) or **JSON** (API).

---

## Authentication flow

### Sign up

1. User fills **signup** form → `POST /signup`
2. Flask checks username isn’t taken
3. Password is **hashed** with `generate_password_hash()` — only the hash is saved
4. New row inserted in `users` table
5. Redirect to login

### Login

1. User submits **login** form → `POST /login`
2. Flask loads user by username from `users`
3. `check_password_hash(stored_hash, typed_password)` — secure compare
4. If OK: `session["user_id"] = user["id"]` — Flask stores this in a **signed cookie**
5. Redirect to dashboard

### Logout

1. `GET /logout` → `session.clear()` removes session data
2. Redirect to login

### Protected routes

Routes like `/dashboard` and `/api/expenses` use `@login_required`:

- If `user_id` not in `session` → redirect to login
- Otherwise → run the route

---

## What is a session?

A **session** lets the server remember who you are **without** sending your password on every request.

1. After login, Flask stores `user_id` in the **session**.
2. Flask sends a **session cookie** to the browser.
3. On later requests, the browser **automatically** sends that cookie back.
4. Flask reads it and knows `session["user_id"]`.

You don’t log in again on every page — until you logout or the session expires.

---

## Database relationships

### `users` table

| Column         | Purpose                          |
|----------------|----------------------------------|
| `id`           | Primary key (unique user number) |
| `username`     | Login name (unique)              |
| `password_hash`| Hashed password (never plain text) |
| `created_at`   | When account was created         |

### `expenses` table

| Column       | Purpose                          |
|--------------|----------------------------------|
| `id`         | Primary key                      |
| `user_id`    | **Foreign key** → `users.id`     |
| `title`      | Expense name                     |
| `amount`     | Cost (number)                    |
| `category`   | Food, Transport, etc.            |
| `created_at` | When expense was added           |

**Relationship:** One user → many expenses.

```
users (1) --------< expenses (many)
        id          user_id
```

Each expense row has `user_id` so we only show **that user’s** expenses:

```sql
SELECT * FROM expenses WHERE user_id = ?
```

---

## CRUD operations

| Operation | HTTP / action        | What happens              |
|-----------|----------------------|---------------------------|
| **C**reate | `POST /api/expenses` | Insert new expense row    |
| **R**ead   | `GET /api/expenses`  | List user’s expenses + total |
| **U**pdate | —                    | Not implemented (optional exercise) |
| **D**elete | `DELETE /api/expenses/<id>` | Remove row if `user_id` matches |

---

## How login works internally

1. Browser sends `username` + `password` in form body.
2. `database.get_user_by_username()` runs SQL: `SELECT * FROM users WHERE username = ?`
3. Werkzeug’s `check_password_hash()`:
   - Takes stored hash from DB
   - Hashes the typed password the same way
   - Compares — **timing-safe**, no plain password stored
4. On success, Flask sets session and returns redirect + `Set-Cookie` header.

---

## How passwords are stored securely

| ❌ Never do this      | ✅ This app does        |
|----------------------|-------------------------|
| Store `"mypass123"`  | Store `"pbkdf2:sha256:..."` hash |
| Compare plain text   | `check_password_hash()` |

**Hashing** is one-way: you can verify a password but not “un-hash” it to get the original.

Library: **Werkzeug** (comes with Flask) — `generate_password_hash` / `check_password_hash`.

---

## API requests (simple)

Dashboard JavaScript uses **fetch**:

```javascript
// READ — list expenses
fetch("/api/expenses")

// CREATE — add expense
fetch("/api/expenses", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ title: "Coffee", amount: 4.5, category: "Food" }),
})

// DELETE
fetch("/api/expenses/5", { method: "DELETE" })
```

- Same origin (`localhost:5000`) → browser sends **session cookie** automatically.
- Flask reads `session["user_id"]` and only returns that user’s data.

---

## Deploy on Render (free tier)

Render hosts your Flask app on the internet.

### Step 1 — Push code to GitHub

1. Create a repo on GitHub.
2. In your project folder:

```powershell
git init
git add .
git commit -m "Initial expense tracker"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/expense-tracker.git
git push -u origin main
```

| Command | What it does |
|---------|----------------|
| `git init` | Start Git in this folder |
| `git add .` | Stage all files for commit |
| `git commit -m "..."` | Save a snapshot locally |
| `git push` | Upload to GitHub |

---

### Step 2 — Add production server package

For production, use **Gunicorn** (not Flask’s built-in server).

Add to `requirements.txt`:

```
gunicorn==22.0.0
```

---

### Step 3 — Create `render.yaml` (optional) or configure in dashboard

**Start command** on Render:

```
gunicorn app:app
```

| Part | Meaning |
|------|---------|
| `gunicorn` | Production WSGI server |
| `app:app` | module `app.py`, variable `app` |

**Build command:**

```
pip install -r requirements.txt
```

---

### Step 4 — Environment variables on Render

In Render → your Web Service → **Environment**:

| Key          | Value                                      |
|--------------|--------------------------------------------|
| `SECRET_KEY` | Long random string (e.g. from password generator) |
| `PYTHON_VERSION` | `3.12.0` (or your version)           |

Never commit real `SECRET_KEY` to GitHub.

---

### Step 5 — SQLite on Render (important note)

Render’s filesystem is **ephemeral** — `expenses.db` may **reset** on redeploy.

For a real production app, use **PostgreSQL** (Render offers a free DB). This project uses SQLite to keep learning simple on localhost.

For a class project on Render, SQLite often works for demos; for persistence, migrate to PostgreSQL later.

---

### Step 6 — Deploy

1. Go to [render.com](https://render.com) → Sign up.
2. **New +** → **Web Service** → Connect GitHub repo.
3. Runtime: **Python 3**
4. Build: `pip install -r requirements.txt`
5. Start: `gunicorn app:app`
6. Click **Create Web Service**.

Render gives you a URL like `https://expense-tracker-xxxx.onrender.com`.

---

## Features checklist

- [x] User signup / login / logout
- [x] Session-based auth
- [x] Password hashing
- [x] Add / delete / list expenses
- [x] Category dropdown
- [x] Total expenses
- [x] Per-user data isolation
- [x] Responsive UI, glassmorphism, dark/light theme

---

## Learning exercises

1. Add **edit expense** (UPDATE in CRUD).
2. Add monthly **charts** with Chart.js.
3. Filter expenses by category.
4. Switch SQLite → PostgreSQL on Render.

---

## License

Free to use for learning and personal projects.
