# api/meme.py
import io
import os
import uuid

from flask import current_app, jsonify, request, send_from_directory
from PIL import Image, UnidentifiedImageError

from backend.api import api_bp
from backend.extensions import db
from backend.models import Meme


def memes_dir():
    path = os.path.join(current_app.instance_path, 'memes')
    os.makedirs(path, exist_ok=True)
    return path


@api_bp.route('/memes', methods=['POST'])
def create_meme():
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
    meme = Meme(title=title[:100], filename=filename)
    db.session.add(meme)
    db.session.commit()

    return jsonify(meme.to_dict()), 201


@api_bp.route('/memes', methods=['GET'])
def list_memes():
    memes = Meme.query.order_by(Meme.created_at.desc(), Meme.id.desc()).all()
    return jsonify({'memes': [m.to_dict() for m in memes]})


@api_bp.route('/memes/<int:meme_id>/image', methods=['GET'])
def get_meme_image(meme_id):
    meme = db.get_or_404(Meme, meme_id)
    return send_from_directory(memes_dir(), meme.filename, mimetype='image/png')


@api_bp.route('/memes/<int:meme_id>', methods=['DELETE'])
def delete_meme(meme_id):
    meme = db.get_or_404(Meme, meme_id)
    path = os.path.join(memes_dir(), meme.filename)
    if os.path.exists(path):
        os.remove(path)
    db.session.delete(meme)
    db.session.commit()
    return '', 204
