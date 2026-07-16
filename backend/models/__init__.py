# models/__init__.py
from backend.extensions import db

from .user import User
from .meme import Meme
from .published import PublishedMeme, StarRating
