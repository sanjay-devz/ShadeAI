# shadeAI — Discover the colours that define you

**shadeAI** is a full-stack personal colour analysis web application built with **Python Flask**, **OpenCV**, **MediaPipe**, **NumPy**, **scikit-learn**, and **SQLite**. Users can upload a portrait photo to receive an estimated skin tone, warm/cool/neutral undertone, curated colour palettes with HEX codes, outfit combinations across occasions, and a personal dashboard for saving collections.

> *Philosophy:* Lighting, camera quality, and makeup can always shift a photograph. shadeAI offers colour suggestions as a thoughtful starting point—never strict fashion rules.

## Features

- **Skin Tone Analysis (`/analyze`)**: Locates balanced facial zones (forehead, left cheek, right cheek) using MediaPipe Face Mesh (with an OpenCV Haar fallback), filters out shadows and highlights in YCrCb/CIELAB space, and clusters dominant skin pixels with K-Means to estimate skin HEX, ITA° depth, and Warm/Cool/Neutral undertone.
- **Privacy-First Processing**: Uploaded images are decoded in-memory and discarded immediately after colour extraction—never written to disk or saved in the database.
- **Analysis Results (`/results`)**: Displays your estimated skin swatch, sampled facial regions, undertone & lighting notes, and personalised colour and outfit previews.
- **Colour Palette Explorer (`/palettes`)**: Browse Core, Complementary, Contrasting, and Everyday Neutral shades with click-to-copy HEX codes, an interactive 3-colour pairing preview, and one-click saving.
- **Outfit Suggestions (`/outfits`)**: Multi-piece clothing colour combinations filtered by undertone and occasion (`Casual`, `Formal`, `Traditional Wear`, `Everyday Styling`).
- **Personal Dashboard & Collections (`/dashboard`, `/collections`)**: View your latest analysis, revisit past results, organise saved shades and outfits into custom collections.
- **User Accounts & Profile (`/signup`, `/login`, `/profile`)**: Session-based authentication with password hashing, style preferences, and one-click history clearing.

## Tech Stack

| Area | Technology |
| :--- | :--- |
| Frontend | HTML5, CSS3, Vanilla JavaScript, Jinja2 |
| Backend | Python, Flask |
| Image Processing | OpenCV (`opencv-python-headless`) |
| Face Detection | MediaPipe |
| Data & Clustering | NumPy, scikit-learn (K-Means) |
| Database | SQLite |

## Getting Started

1. **Create and activate the virtual environment** (Python 3.12 recommended for MediaPipe):
   ```bash
   uv venv --python 3.12 .venv
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```

2. **Run the development server**:
   ```bash
   python app.py
   ```
   Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

3. **Run the test suite**:
   ```bash
   pytest
   ```
