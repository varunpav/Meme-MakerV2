import os
from datetime import timedelta


class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///meme_maker.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # uploads capped at 16 MB

    # cookie hardening: JS can't read it, cross-site requests don't send it.
    # anonymous sessions expire with the browser; signed-in sessions become
    # permanent (see auth._start_session) and last 30 days
    SECRET_KEY = os.environ.get('SECRET_KEY')  # falls back to instance/secret_key
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=30)
