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
- frontend: react, typescript, vite
- backend: python, fastapi
- data: sqlite
- planned ml: pytorch, frozen clip embeddings
- planned hardware: microcontroller through an adapter


## working local application

the first milestone is a persistent, image-focused handbag rating app. it imports the supplied 50-item collection, saves yes/no preferences for the default local profile, shows progress, and supports undo during the current page session. no ml or hardware integration is installed.

requires python 3.12+ and node 22+ with npm. from the repository root:

```sh
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
.venv/bin/python -m backend.catalog data/taste_handbags_50_specs.csv
.venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

in another terminal:

```sh
cd frontend
npm ci
npm run dev
```

open http://127.0.0.1:5173. keep both processes running; stop with ctrl-c and use the same commands to resume. the backend stores progress in `data/taste.sqlite3`, independently of browser storage. you do not need to reimport when restarting.

### restarting from a new terminal

run the backend from the repository root (not from `frontend`):

```sh
cd /Users/sophialiau/Documents/GitHub/taste
.venv/bin/python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

run the frontend in a second terminal:

```sh
cd /Users/sophialiau/Documents/GitHub/taste/frontend
npm run dev
```

if you see `address already in use`, an earlier server is still running. stop it with ctrl-c in its original terminal before starting another copy. on macos, `lsof -nP -iTCP:8000 -sTCP:LISTEN` identifies the backend listener; use port `5173` for the frontend. if the original terminal is unavailable, inspect the reported process and use `kill <PID>` only for that taste server. a missing `.venv/bin/python` usually means you are in the wrong folder or have not completed installation.

use **y / right arrow** for yes, **n / left arrow** for no, and **u** to undo. images appear in ascending item-id order. the question is whether you like the appearance, independently of price or need. saves must succeed before the next bag appears. if a response is unconfirmed, retry checks the same operation without making duplicate labels. a page refresh restores saved progress; session undo history ends on refresh.

missing/unreadable images are reported and excluded from available totals. an image that disappears after loading blocks rating until restored/reloaded. empty and complete collections have explicit states. backend/save failures leave a retry action; a confirmed save followed by a loading failure is reported separately.

### checks

```sh
.venv/bin/python -m pytest backend/tests -q
cd frontend
npm run build
```

tests use temporary databases and synthetic test images. see [data setup and export](data/README.md) and [architecture](docs/architecture.md) for configuration, schema versioning and future boundaries.

### current limitations and next increment

local use only: no authentication, profile picker, recommendations or physical device. undo is scoped to the mounted browser session; newer conflicting corrections cannot be undone over. imports update/add records and do not remove absent items. the next smallest useful increment is profile creation/selection so a friend can rate the shared collection independently.
