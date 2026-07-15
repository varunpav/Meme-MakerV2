# api/auth.py
import re

from flask import jsonify, request, session

from backend.api import api_bp
from backend.extensions import db
from backend.models import Meme, User

USERNAME_RE = re.compile(r'^[A-Za-z0-9_]{3,30}$')
MIN_PASSWORD_LENGTH = 8


def current_user():
    user_id = session.get('user_id')
    return db.session.get(User, user_id) if user_id else None


def _claim_session_memes(user):
    """Move the anonymous session's memes into the account, making them permanent."""
    gallery_id = session.get('gallery_id')
    if not gallery_id:
        return 0
    claimed = (Meme.query
               .filter_by(session_id=gallery_id, user_id=None)
               .update({'user_id': user.id, 'session_id': None},
                       synchronize_session=False))
    db.session.commit()
    return claimed


def _start_session(user):
    # claim before clearing — clearing drops the anonymous gallery id.
    # fresh session prevents fixation; permanent keeps accounts signed in
    _claim_session_memes(user)
    session.clear()
    session['user_id'] = user.id
    session.permanent = True


@api_bp.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    if not USERNAME_RE.match(username):
        return jsonify({'error': 'Username must be 3-30 letters, digits, or underscores'}), 400
    if len(password) < MIN_PASSWORD_LENGTH:
        return jsonify({'error': f'Password must be at least {MIN_PASSWORD_LENGTH} characters'}), 400
    if User.query.filter(db.func.lower(User.username) == username.lower()).first():
        return jsonify({'error': 'That username is already taken'}), 409

    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    _start_session(user)
    return jsonify(user.to_dict()), 201


@api_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get('username') or '').strip()
    password = data.get('password') or ''

    user = User.query.filter(db.func.lower(User.username) == username.lower()).first()
    if user is None or not user.check_password(password):
        return jsonify({'error': 'Invalid username or password'}), 401

    _start_session(user)
    return jsonify(user.to_dict())


@api_bp.route('/auth/logout', methods=['POST'])
def logout():
    # back to a fresh anonymous browser-session gallery
    session.clear()
    return '', 204


@api_bp.route('/auth/me', methods=['GET'])
def me():
    user = current_user()
    return jsonify({'user': user.to_dict() if user else None})
