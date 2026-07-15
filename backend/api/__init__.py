from flask import Blueprint

api_bp = Blueprint('api', __name__)

from backend.api import auth, meme, social  # noqa: E402,F401  (routes attach to api_bp)
