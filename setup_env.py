"""Create .env with two random keys. Never overwrites an existing .env."""
import os
import secrets

from cryptography.fernet import Fernet

if os.path.exists(".env"):
    print(".env already exists, nothing changed.")
else:
    with open(".env", "w", encoding="utf-8") as f:
        f.write(f"SECRET_KEY={secrets.token_hex(32)}\n")
        f.write(f"PLATE_KEY={Fernet.generate_key().decode()}\n")
    print("Created .env")
