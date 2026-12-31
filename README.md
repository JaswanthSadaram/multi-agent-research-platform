# Research Platform

Ask a question, and AI agents search the web and write a report. Reports are saved in Postgres.

```text
React (web/)  ->  FastAPI (app/api.py)  ->  agents (app/llm.py)  ->  Groq and Tavily
                         |
                      Postgres
```

## Set up once

You need Python 3.14, Node 24 and Docker Desktop (running). `app/.env` must already contain `GROQ_API_KEY` and `TAVILY_API_KEY`.

```powershell
.\venv\Scripts\Activate.ps1
pip install pipenv
pipenv sync --dev
cd app
python setup_env.py      # choose your login password
cd ..
docker compose --env-file app/.env up -d
cd web
npm install
```

## Run

Use two terminals, both starting in the project folder.

```powershell
# Terminal 1: API
.\venv\Scripts\Activate.ps1
cd app
uvicorn api:app
```

```powershell
# Terminal 2: website
cd web
npm run dev
```

Open http://localhost:5173. Use `localhost`, not `127.0.0.1` or your network address.

## Good to know

- **Use Neon instead of Docker:** replace `DATABASE_URL` in `app/.env` with the address Neon gives you.
- **Change your password:** delete the `APP_PASSWORD_HASH` line in `app/.env`, run `python setup_env.py` and restart the API. To also log out every device, delete the `SESSION_SECRET` line too.
- **Tests delete all rows**, so give them a separate, empty database:

```powershell
$env:TEST_DATABASE_URL = "postgresql://..."
python -m pytest
```
