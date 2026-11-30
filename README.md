# Meme Maker

## Description
Meme Maker is a full-stack web application that allows users to create custom memes. It uses a Python Flask backend for storage and a React frontend for a dynamic user experience. Paste (Ctrl+V), drag-and-drop, or upload an image, add classic meme text — big white letters with a black outline — then download it or save it to your gallery.

Originally created using Java and a simple JPanel GUI, it was repurposed for the sake of allowing others to use the app. I was actually interviewing for a SWE intern role at MITRE where an interviewer asked me about Meme Magic - A class project at UVA for CS 2110 (repo on my page) and if I were to repurpose it what tech stack I would use.

Personally, I use it to take pictures of friends doing something dumb and captioning the picture with something even dumber.

### Quick Look
<img width="1065" height="777" alt="image" src="https://github.com/user-attachments/assets/f7c187de-f761-4035-9a71-239d9733def7" />


## Features
- Paste, drag-and-drop, or upload images to create memes
- Classic top/bottom meme text (Impact, white with black outline) with live canvas preview and adjustable size
- Download memes as PNG
- Save memes to a private gallery with zero friction — no account needed; each browser session gets its own temporary gallery (via a signed HttpOnly cookie) that expires when the browser closes, and unclaimed memes are swept from the server after 24 hours
- Optionally create an account (username + password, no third-party login) to keep your gallery permanently — the memes from your current session come with you when you register or sign in
- Leaderboard: publish a meme from your gallery (once per meme) to a public pool capped at 10 — the oldest entry is deleted outright when an 11th arrives, along with its ratings
- Two ways to rank published memes: 5-star ratings (0.5 increments, one per account/guest session, re-rating updates it) and head-to-head matchups scored with chess ELO (K=32, everyone starts at 1400)
- Leaderboard shows the top 10 by combined score — the average of the star rating (defaults to 2.5 when unrated) and ELO mapped onto the same 0-5 scale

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
Galleries are private to their owner — an anonymous browser session or a signed-in account. Other visitors get empty lists and 404s.

- `POST /api/memes` — multipart form with `image` file and optional `title`; stores the meme
- `GET /api/memes` — list the current gallery's memes
- `GET /api/memes/<id>/image` — fetch one of the current gallery's meme PNGs
- `DELETE /api/memes/<id>` — delete one of the current gallery's memes
- `POST /api/memes/<id>/publish` — publish one of the current gallery's memes to the leaderboard pool (once per meme)
- `GET /api/leaderboard` — public: the top 10 published memes by combined score
- `GET /api/published/<id>/image` — public: a published meme's PNG
- `GET /api/rating/memes` — public: all published memes with `my_rating` for the current user/guest
- `POST /api/rating/stars` — JSON `{meme_id, value}`; upserts a 0.5-5 star rating for the current user/guest
- `GET /api/rating/matchup` — public: a random pair of published memes to vote on
- `POST /api/rating/matchup` — JSON `{winner_id, loser_id}`; applies an ELO update to both memes
- `POST /api/auth/register` — JSON `{username, password}`; creates an account and claims the session's memes
- `POST /api/auth/login` — JSON `{username, password}`; signs in and claims the session's memes
- `POST /api/auth/logout` — returns to a fresh anonymous gallery
- `GET /api/auth/me` — the signed-in user, or `null`
