# backend/__init__.py
import os
import secrets

from flask import Flask
from sqlalchemy import inspect, text

from backend.config import Config
from backend.extensions import db


def _ensure_secret_key(app):
    """Load a persistent secret key, generating one on first run."""
    if app.config.get('SECRET_KEY'):
        return
    os.makedirs(app.instance_path, exist_ok=True)
    path = os.path.join(app.instance_path, 'secret_key')
    if not os.path.exists(path):
        with open(path, 'w') as f:
            f.write(secrets.token_hex(32))
    with open(path) as f:
        app.config['SECRET_KEY'] = f.read().strip()


def _migrate(app):
    """Tiny in-place migration: add meme ownership columns to older databases."""
    with app.app_context():
        db.create_all()
        columns = [c['name'] for c in inspect(db.engine).get_columns('meme')]
        if 'session_id' not in columns:
            db.session.execute(text('ALTER TABLE meme ADD COLUMN session_id VARCHAR(32)'))
        if 'user_id' not in columns:
            db.session.execute(text('ALTER TABLE meme ADD COLUMN user_id INTEGER'))
        if 'published_at' not in columns:
            db.session.execute(text('ALTER TABLE meme ADD COLUMN published_at TIMESTAMP'))
        published_columns = [c['name']
                             for c in inspect(db.engine).get_columns('published_meme')]
        if 'elo' not in published_columns:
            db.session.execute(text(
                'ALTER TABLE published_meme ADD COLUMN elo FLOAT NOT NULL DEFAULT 1400'))
        db.session.commit()


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    _ensure_secret_key(app)
    db.init_app(app)

    from backend.main import main_bp
    from backend.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    _migrate(app)

    return app
