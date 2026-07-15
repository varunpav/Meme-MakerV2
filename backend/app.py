import os
import sys

# allow `python backend/app.py` from anywhere by putting the repo root on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
