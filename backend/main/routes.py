import os

from flask import current_app, render_template, send_from_directory

from backend.main import main_bp


def frontend_dist():
    repo_root = os.path.dirname(current_app.root_path)
    return os.path.join(repo_root, 'frontend', 'dist')


@main_bp.route('/')
def index():
    dist = frontend_dist()
    if os.path.exists(os.path.join(dist, 'index.html')):
        return send_from_directory(dist, 'index.html')
    # fallback when the React app hasn't been built yet
    return render_template('index.html')


@main_bp.route('/assets/<path:filename>')
def assets(filename):
    return send_from_directory(os.path.join(frontend_dist(), 'assets'), filename)
