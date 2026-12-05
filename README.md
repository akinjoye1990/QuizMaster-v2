# QuizMaster

An open-source quiz platform for schools. Teachers create quizzes, students sit them in a timed interface, and admins manage classes, subjects and results.

Built with **FastAPI + MongoDB** on the backend and **React 19 + Tailwind CSS** on the frontend.

> **Status: early stage.** This is an initial scaffold, not a finished product. See [Project status](#project-status) for exactly what works today.

## Features

### Working today

- Login page — accounts are provisioned by admins and teachers; there is no public sign-up
- Single-question-at-a-time quiz view with a numbered question palette (green for answered, grey for unattempted) and Previous / Next / Submit controls
- Timed quizzes with automatic submission on expiry
- FastAPI backend with CORS and MongoDB access via Motor, with routes for authentication and quiz delivery
- Seeding script that creates sample Admin, Teacher and Student accounts plus placeholder quiz content

### Planned

- Rich-text question authoring and MathJax rendering of mathematical expressions
- Optional image attachments on questions and on individual answer options
- Question and option randomisation, and a configurable results screen (with or without correct answers)
- CSV import/export for students and for questions
- Class, category and subject management, student assignment, and result viewing
- PDF result reports and an admin dashboard

## Project status

**Known issue:** MongoDB `ObjectId` values are not JSON-serialisable across the API boundary, so responses containing database IDs fail to serialise. Converting IDs to strings for API responses is the first task for anyone picking this up.

## Repository layout

```
backend/            FastAPI application and MongoDB access
  server.py         Main API application (auth, quiz routes, CORS)
  populate_db.py    Seeds sample users and quiz data
  requirements.txt  Python dependencies
frontend/           React app (Create React App + CRACO + Tailwind)
  src/              Application components and styles
backend_test.py     Backend integration tests
simple_test.py      Smoke tests
test_serialization.py  Tests covering the ObjectId serialisation issue
test_result.md      Notes from the initial test run
```

## Getting started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then edit .env
python populate_db.py             # creates sample users and quiz data
uvicorn server:app --reload
```

### Frontend

```bash
cd frontend
yarn install
cp .env.example .env             # point REACT_APP_BACKEND_URL at your backend
yarn start
```

The app runs at http://localhost:3000 and talks to the URL in `REACT_APP_BACKEND_URL`.

## Environment variables

`backend/.env`

| Variable | Purpose |
| --- | --- |
| `MONGO_URL` | MongoDB connection string, e.g. `mongodb://localhost:27017` |
| `DB_NAME` | Database name to use |
| `STRIPE_API_KEY` | Optional. Only needed if you add payment features; leave blank otherwise |

`frontend/.env`

| Variable | Purpose |
| --- | --- |
| `REACT_APP_BACKEND_URL` | Base URL of the FastAPI backend |
| `WDS_SOCKET_PORT` | Optional. Only needed when running behind a proxy that terminates HTTPS |

Never commit a real `.env` — it is git-ignored, and `*.env.example` files are the templates to copy from.

`populate_db.py` creates one account for each role (admin, teacher, student). Read that script for the seeded usernames and passwords.

## Contributing

Issues and pull requests are welcome. If you are new to the codebase, the `ObjectId` serialisation fix above is the most useful place to start. Please run `backend_test.py` and `test_serialization.py` before opening a pull request.

## Licence

[MIT](LICENSE) — free to use, modify and distribute, including commercially, with attribution.
