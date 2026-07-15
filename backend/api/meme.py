# api/meme.py
import io
import os
import uuid
from datetime import datetime, timedelta

from flask import current_app, jsonify, request, send_from_directory, session
from PIL import Image, UnidentifiedImageError

from backend.api import api_bp
from backend.api.auth import current_user
from backend.extensions import db
from backend.models import Meme

# anonymous galleries are ephemeral: the cookie dies with the browser session,
# and unclaimed memes older than this get swept from the database and disk.
# memes claimed by an account (user_id set) are permanent.
GALLERY_RETENTION = timedelta(hours=24)


def memes_dir():
    path = os.path.join(current_app.instance_path, 'memes')
    os.makedirs(path, exist_ok=True)
    return path


def _gallery_id(create=False):
    """Random id in a signed, HttpOnly, browser-session cookie."""
    gallery_id = session.get('gallery_id')
    if gallery_id is None and create:
        gallery_id = uuid.uuid4().hex
        session['gallery_id'] = gallery_id
    return gallery_id


def _owned_meme_or_none(meme_id):
    # 404 for other owners' ids so they look nonexistent
    meme = db.session.get(Meme, meme_id)
    if meme is None:
        return None
    user = current_user()
    if user is not None:
        return meme if meme.user_id == user.id else None
    gallery_id = _gallery_id()
    if gallery_id and meme.user_id is None and meme.session_id == gallery_id:
        return meme
    return None


def _sweep_expired():
    cutoff = datetime.utcnow() - GALLERY_RETENTION
    expired = Meme.query.filter(Meme.user_id.is_(None),
                                Meme.created_at < cutoff).all()
    for meme in expired:
        try:
            os.remove(os.path.join(memes_dir(), meme.filename))
        except OSError:
            pass
        db.session.delete(meme)
    if expired:
        db.session.commit()


@api_bp.route('/memes', methods=['POST'])
def create_meme():
    _sweep_expired()

    file = request.files.get('image')
    if file is None or file.filename == '':
        return jsonify({'error': 'No image provided'}), 400

    data = file.read()
    try:
        # verify() detects truncated/corrupt data, then re-open to actually decode
        Image.open(io.BytesIO(data)).verify()
        image = Image.open(io.BytesIO(data))
        image.load()
    except (UnidentifiedImageError, OSError):
        return jsonify({'error': 'File is not a valid image'}), 400

    if image.mode not in ('RGB', 'RGBA'):
        image = image.convert('RGBA')

    filename = f'{uuid.uuid4().hex}.png'
    image.save(os.path.join(memes_dir(), filename), format='PNG')

    title = (request.form.get('title') or '').strip() or 'Untitled meme'
    user = current_user()
    meme = Meme(title=title[:100], filename=filename,
                user_id=user.id if user else None,
                session_id=None if user else _gallery_id(create=True))
    db.session.add(meme)
    db.session.commit()

    return jsonify(meme.to_dict()), 201


@api_bp.route('/memes', methods=['GET'])
def list_memes():
    user = current_user()
    if user is not None:
        query = Meme.query.filter_by(user_id=user.id)
    else:
        gallery_id = _gallery_id()
        if gallery_id is None:
            return jsonify({'memes': []})
        query = Meme.query.filter_by(session_id=gallery_id, user_id=None)
    memes = query.order_by(Meme.created_at.desc(), Meme.id.desc()).all()
    return jsonify({'memes': [m.to_dict() for m in memes]})


@api_bp.route('/memes/<int:meme_id>/image', methods=['GET'])
def get_meme_image(meme_id):
    meme = _owned_meme_or_none(meme_id)
    if meme is None:
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory(memes_dir(), meme.filename, mimetype='image/png')


@api_bp.route('/memes/<int:meme_id>', methods=['DELETE'])
def delete_meme(meme_id):
    meme = _owned_meme_or_none(meme_id)
    if meme is None:
        return jsonify({'error': 'Not found'}), 404
    path = os.path.join(memes_dir(), meme.filename)
    if os.path.exists(path):
        os.remove(path)
    db.session.delete(meme)
    db.session.commit()
    return '', 204
