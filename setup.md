# Local Setup (PowerShell)

## Prerequisites

- [UV](https://docs.astral.sh/uv/getting-started/installation/) — install with:
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- Git

## 1. Enter project

```powershell
cd C:\Users\erlan\work\personal\blog-map
```

## 2. Create virtual environment and install dependencies

```powershell
uv venv
.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

If you get an execution policy error on `Activate.ps1`, run this first:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## 3. Set up environment variables

```powershell
Copy-Item .env.example .env
```

Then open `.env` and fill in the values. See `get-env.md` for details on each variable.

## 4. Run migrations

```powershell
python manage.py makemigrations places
python manage.py migrate
```

## 5. Create a superuser (optional, for admin panel)

```powershell
python manage.py createsuperuser
```

## 6. Start the development server

```powershell
python manage.py runserver
```

The app will be available at:

- Map page: http://localhost:8000/
- Admin panel: http://localhost:8000/admin/

## Quick start (after initial setup)

```powershell
cd C:\Users\erlan\work\personal\blog-map
.venv\Scripts\Activate.ps1
python manage.py runserver
```
