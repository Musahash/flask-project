# ParkPermit

Students request campus parking permits and see only their own. A parking officer approves or
rejects requests. Plate numbers are encrypted. All data is invented.
Run the attacks only against your own copy on localhost.

Made by: Musa Bahaaldin and Daniyal Hazhar

## Start (Windows PowerShell)

    python -m venv venv
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
    venv\Scripts\activate
    pip install -r requirements.txt
    python setup_env.py
    python seed.py
    python run.py

On macOS or Linux, use `python3 -m venv venv` and `source venv/bin/activate` instead of the first three lines.
Open http://127.0.0.1:5000

## Test accounts

| Role | Email | Password |
|---|---|---|
| Officer | officer@uni.test | Barrier-Gate-2026 |
| Student | sara@uni.test | SpringParking1 |
| Student | omar@uni.test | Quiet-Garage-77 |

## Tests

    python -m pytest -v

## Attack demos

Run `python seed.py` before each demo so permit 1 is Pending again. Use `127.0.0.1`, not `localhost`.

| Concept | Defence OFF | Defence ON | Attack |
|---|---|---|---|
| Roles | `python run.py --weak roles` | `python run.py` | Sign in as sara, open http://127.0.0.1:5000/officer and approve permit 1 |
| CSRF protection | `python run.py --weak csrf` | `python run.py` | Sign in as the officer. In a second terminal run `python -m http.server 8000 --bind 127.0.0.1 --directory attack`, then open http://127.0.0.1:8000 |
| Rate limiting | `python run.py --weak limit` | `python run.py` | In a second terminal run `python attack/guess_passwords.py` |

With the rate limit ON, you can sign in 5 times per minute. Restart the app to reset the count.

## Files

| File | What it does |
|---|---|
| `run.py` | Starts the app and can switch one defence off |
| `parkpermit/__init__.py` | Settings, keys, error page |
| `parkpermit/defences.py` | Roles, CSRF protection, rate limit |
| `parkpermit/forms.py` | Input validation |
| `parkpermit/database.py` | SQLite and plate encryption |
| `parkpermit/views.py` | All pages |
| `attack/` | Attack page and password guesser |
| `tests/` | pytest tests |
