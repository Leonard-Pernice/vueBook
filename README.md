# Book

A web novel with game elements. While you scroll, the character sheet, quests, inventory and so on always show the situation at the point you have reached.

- **Frontend:** Vue 3, Pinia, Tailwind and Vite, in `src/`
- **Backend:** Django and Django REST framework with SQLite, in `book_django/`

## Getting started

The dev container installs everything. Without it:

```sh
npm install
cp book_django/.env.example book_django/.env
python3 -m venv .venv
.venv/bin/pip install -r book_django/requirements.txt
.venv/bin/python book_django/manage.py migrate
```

Start both servers, each in its own terminal, and open http://127.0.0.1:5173:

```sh
.venv/bin/python book_django/manage.py runserver
npm run dev
```

Sign up, create a book on the account page and import your chapter files there. For the admin at http://127.0.0.1:8000/admin/, create an account with `manage.py createsuperuser`.

## Checks

```sh
cd book_django && ../.venv/bin/python manage.py test   # backend
npm test                                               # frontend logic
npm run lint
```

## How the story is stored

Everything in the story (a stat, a quest, an item) has one row. Each time it changes, a *state* row stores the new values and the paragraph where it happened. The situation at any point is the latest state up to there, so chapters continue from each other without copying anything.

| File | Purpose |
|---|---|
| `bookDB/models.py` | The database |
| `bookDB/importer.py` | Turns a chapter file into paragraphs and states |
| `bookDB/formulas.py` | Experience, training and level-ups |
| `bookDB/story.py` | Collects what is needed to read a chapter |
| `src/help/story.js` | Works out the situation at the reader's position |

## Chapter files

`Chapter Processing.ipynb` turns HTML chapters into JSON files:

```json
{ "player": "Kale", "content": [[{ "class": "dmgtaken", "dmg": "-20" }, "The claw hits you."]] }
```

`player` is optional. It sets the chapter's main player, who is also meant by every event that names nobody. Otherwise that is the first player of the book. `templates.html` has examples of the events.

An import is stored completely or not at all. Importing a chapter again replaces it and recalculates all later ones.

## Going live

Leave `DJANGO_DEBUG` out and set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` (see `.env.example`). Serve the website and `/api` from the same domain over HTTPS.
