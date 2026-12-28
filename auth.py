from pwdlib import PasswordHash
import os
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv


password_hash = PasswordHash.recommended()



load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")

def create_token(user_id: int):
    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    data = {"sub": str(user_id), "exp": expires}
    return jwt.encode(data, SECRET_KEY, algorithm="HS256")