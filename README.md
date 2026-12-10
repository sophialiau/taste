# taste
i've always been fascinated with people's individual tastes. i think it's really cool how certain colors, textures and shapes could translate so strongly in our emotions. (in an incredibily fabulous, nuanced, fashion focused but nerdy way.) 

our personal taste is shaped by our experiences and the world around us. obviously in this day and age, it's heavily shaped by algorithms. so i wanted to see if i could train a model to predict my emotions (like/dislike) to things. because this girl has strong feelings about purses and shoes.

## goals
gain more exposure to building:
a. neural network
b. microcontrollers & pcbs

create a product:
a. that is fun & engaging
b. personal to me
c. technically challenging (...?)
d. repeatable, wanting to train models on my friend's tastes!

## stack
- Frontend: React, TypeScript, Vite
- Backend: Python, FastAPI
- Data: SQLite
- Planned ML: PyTorch, frozen CLIP embeddings
- Planned hardware: microcontroller through an adapter


## Working local application

The first milestone is a persistent, image-focused handbag rating app. It imports the supplied 50-item collection, saves yes/no preferences for the default local profile, shows progress, and supports undo during the current page session. No ML or hardware integration is installed.

Requires Python 3.12+ and Node 22+ with npm. From the repository root:

```sh
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
.venv/bin/python -m backend.catalog data/taste_handbags_50_specs.csv
.venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

In another terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173. Keep both processes running; stop with Ctrl-C and use the same commands to resume. The backend stores progress in `data/taste.sqlite3`, independently of browser storage. You do not need to reimport when restarting.

Use **Y / right arrow** for yes, **N / left arrow** for no, and **U** to undo. Images appear in ascending item-ID order. The question is whether you like the appearance, independently of price or need. Saves must succeed before the next bag appears. If a response is unconfirmed, retry checks the same operation without making duplicate labels. A page refresh restores saved progress; session undo history ends on refresh.

Missing/unreadable images are reported and excluded from available totals. An image that disappears after loading blocks rating until restored/reloaded. Empty and complete collections have explicit states. Backend/save failures leave a retry action; a confirmed save followed by a loading failure is reported separately.

### Checks

```sh
.venv/bin/python -m pytest backend/tests -q
cd frontend
npm run build
```

Tests use temporary databases and synthetic test images. See [data setup and export](data/README.md) and [architecture](docs/architecture.md) for configuration, schema versioning and future boundaries.

### Current limitations and next increment

Local use only: no authentication, profile picker, recommendations or physical device. Undo is scoped to the mounted browser session; newer conflicting corrections cannot be undone over. Imports update/add records and do not remove absent items. The next smallest useful increment is profile creation/selection so a friend can rate the shared collection independently.
