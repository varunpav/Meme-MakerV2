# Meme Maker

## Description
Meme Maker is a full-stack web application that allows users to create custom memes. It uses a Python Flask backend for storage and a React frontend for a dynamic user experience. Paste (Ctrl+V), drag-and-drop, or upload an image, add classic meme text — big white letters with a black outline — then download it or save it to your gallery.

Originally created using Java and a simple JPanel GUI, it was repurposed for the sake of allowing others to use the app. I was actually interviewing for a SWE intern role at MITRE where an interviewer asked me about Meme Magic - A class project at UVA for CS 2110 (repo on my page) and if I were to repurpose it what tech stack I would use.

Personally, I use it to take pictures of friends doing something dumb and captioning the picture with something even dumber.

## Features
- Paste, drag-and-drop, or upload images to create memes
- Classic top/bottom meme text (Impact, white with black outline) with live canvas preview and adjustable size
- Download memes as PNG
- Save memes to a gallery (stored on the backend with SQLite + files on disk)

## Technologies Used
- **Frontend**: React.js (Vite)
- **Backend**: Python, Flask
- **Database**: SQLite
- **Image Processing**: Pillow (validation and PNG normalization), HTML5 Canvas (text rendering)

## Getting Started

### Prerequisites
- Python 3
- Node.js and npm

### Installation

```bash
# backend
python -m venv venv
venv/Scripts/pip install -r backend/requirements.txt   # (bin/pip on macOS/Linux)

# frontend
cd frontend
npm install
npm run build
cd ..
```

### Running

```bash
venv/Scripts/python -m flask --app backend run
```

Then open http://localhost:5000 — Flask serves the built React app and the API.

For frontend development with hot reload, additionally run `npm run dev` in `frontend/` and open the Vite URL (it proxies `/api` to Flask on port 5000).

### Tests

```bash
venv/Scripts/python -m pytest tests
```

## API
- `POST /api/memes` — multipart form with `image` file and optional `title`; stores the meme
- `GET /api/memes` — list saved memes
- `GET /api/memes/<id>/image` — fetch a saved meme PNG
- `DELETE /api/memes/<id>` — delete a saved meme
