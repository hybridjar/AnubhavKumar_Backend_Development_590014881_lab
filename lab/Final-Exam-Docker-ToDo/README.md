# Final Examination Task — Containerize an Existing Application

**Course:** Backend Development (CSFS3008P) | **Student:** Uday Bansal (590013278)

---

## Application Description

**Task Tracker** is my Django To-Do application from [Experiment 15](../Experiment-15-Django-ToDo/README.md), packaged to run inside a Docker container. Tasks are stored in a SQLite database. The database file sits in a host folder (`docker-data/`) that is mounted into the container as a volume, so the tasks survive when the container is stopped, removed and created again.

| Operation | How | URL |
|---|---|---|
| **Create** a task | "Add a Task" form | `/add/` |
| **View** all tasks | Home page, newest first | `/` |
| **Update** a task's title | "Edit" button | `/edit/<id>/` |
| **Complete** / un-complete a task | "Mark Complete" / "Mark Incomplete" | `POST /toggle/<id>/` |
| **Delete** a task | "Delete" button (asks for confirmation) | `POST /delete/<id>/` |
| Admin panel | Django admin | `/admin/` |

### What changed from Experiment 15

| Change | Why |
|---|---|
| Added an **Edit** page (`edit_task` view, URL, template, 4 tests) | The exam requires create, update, complete *and* delete |
| Database path read from `DATA_DIR` (`/app/data` in the container) | The volume must hold the database |
| `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` read from environment variables; if no key is given, one is generated once and saved in `docker-data/.secret_key` | No secret inside the image or the source code |
| Served by **Gunicorn** on `0.0.0.0:3000` instead of `runserver` | `runserver` is only for development; the app must listen on `0.0.0.0` |
| **WhiteNoise** serves CSS/JS/images | Django does not serve static files when `DEBUG=False` |
| `logo.png` replaced with `logo.svg` | The old file was not a logo image |

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13 (`python:3.13-slim` image) | Runtime |
| Django 6.1 | Web framework (models, views, templates, admin) |
| SQLite | Database — one file, `db.sqlite3`, in `docker-data/` |
| Gunicorn 27 | Production WSGI server inside the container |
| WhiteNoise 6 | Serves static files |
| Docker / Docker Desktop | Image build and container runtime |
| HTML, CSS, JavaScript | Django templates, styling, delete confirmation |

## Project Structure

```
Final-Exam-Docker-ToDo/
├── Dockerfile              # How the image is built
├── .dockerignore           # Files kept out of the image
├── .gitignore              # Keeps docker-data/.secret_key out of Git
├── requirements.txt        # Django, gunicorn, whitenoise (pinned versions)
├── manage.py
├── todo_project/           # Django project (settings.py reads DATA_DIR, secret key, debug)
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── todo/                   # The To-Do app
│   ├── models.py           # Task: title, completed, created_at
│   ├── views.py            # list / add / edit / toggle / delete
│   ├── urls.py
│   ├── tests.py            # 19 tests
│   ├── migrations/
│   ├── templates/todo/     # base, header, footer, task_list, add_task, edit_task
│   └── static/todo/        # css, js, images
├── docker-data/            # PERSISTENT DATA (mounted at /app/data)
│   └── db.sqlite3          # the SQLite database with the tasks
└── screenshot/             # Submission evidence (21 screenshots)
```

## Dockerfile Explained

```dockerfile
FROM python:3.13-slim                     # 1. base image
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app                              # 2. working directory
COPY requirements.txt .                   # 3. copy dependency file first (layer caching)
RUN pip install --no-cache-dir -r requirements.txt   # 4. install dependencies
COPY . .                                  # 5. copy source code
RUN python manage.py collectstatic --noinput        #    gather static files
ENV PORT=3000 DATA_DIR=/app/data DJANGO_DEBUG=False # 6. app port, data folder, production mode
RUN mkdir -p /app/data
VOLUME ["/app/data"]                      #    data folder is a volume
EXPOSE 3000                               # 7. container port
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn todo_project.wsgi:application --bind 0.0.0.0:${PORT} --workers 2 --access-logfile -"]
                                          # 8. start: create tables, then run Gunicorn on 0.0.0.0
```

| Requirement | Line |
|---|---|
| Appropriate base image | `FROM python:3.13-slim` |
| Working directory | `WORKDIR /app` |
| Copy dependency files | `COPY requirements.txt .` |
| Install dependencies | `RUN pip install ...` |
| Copy source code | `COPY . .` |
| Set the application port | `ENV PORT=3000` |
| Expose the container port | `EXPOSE 3000` |
| Start command | `CMD [...]` |
| Listen on `0.0.0.0` | `gunicorn --bind 0.0.0.0:${PORT}` |

`requirements.txt` is copied and installed **before** the source code. Docker caches each step, so changing a template or view rebuilds only the last steps instead of downloading the packages again.

`migrate` runs every time the container starts. On the first start it creates the tables in `docker-data/db.sqlite3`; on later starts it prints `No migrations to apply.` and leaves the data alone.

## .dockerignore

`docker-data/`, `.venv/`, `__pycache__/`, `*.sqlite3`, `.env`, `.git/`, the screenshots and the README are kept out of the image. The database is **never baked into the image**. It comes only from the mounted volume.

---

## Local Setup (without Docker)

```powershell
cd "lab/Final-Exam-Docker-ToDo"
python -m venv .venv
.\.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
$env:DJANGO_DEBUG = "True"            # macOS/Linux: export DJANGO_DEBUG=True
python manage.py migrate
python manage.py runserver            # http://127.0.0.1:8000
python manage.py test todo            # 19 tests
```

Locally the database is also created in `docker-data/db.sqlite3`.

## Build the Docker Image

Start **Docker Desktop** first, then from this folder:

```powershell
docker build -t todo-app:v1 .
```

Check the image:

```powershell
docker images todo-app
```

## Run the Container (with persistent storage)

**Windows PowerShell:**

```powershell
docker run -d `
  --name todo-app `
  -p 8080:3000 `
  -v "${PWD}/docker-data:/app/data" `
  todo-app:v1
```

**macOS / Linux / Git Bash:**

```bash
docker run -d \
  --name todo-app \
  -p 8080:3000 \
  -v "$(pwd)/docker-data:/app/data" \
  todo-app:v1
```

| Option | Meaning |
|---|---|
| `-d` | Run in the background (detached) |
| `--name todo-app` | Give the container a fixed name |
| `-p 8080:3000` | **Port mapping**: host port 8080 → container port 3000 |
| `-v "${PWD}/docker-data:/app/data"` | **Volume mapping**: host folder → container folder |
| `todo-app:v1` | The image to run |

## Application URL

**<http://localhost:8080>**

Optional: create an admin user for `/admin/`:

```powershell
docker exec -it todo-app python manage.py createsuperuser
```

## Volume Mapping Explained

```
   HOST (my laptop)                                   CONTAINER
   lab/Final-Exam-Docker-ToDo/docker-data/   <==>   /app/data/
        db.sqlite3                                    db.sqlite3   <- Django writes here
```

- Inside the container, Django saves the database at `/app/data/db.sqlite3`, because the Dockerfile sets `DATA_DIR=/app/data`.
- `-v "${PWD}/docker-data:/app/data"` makes `/app/data` **the same folder** as `docker-data/` on the laptop. A file written in one place appears in the other.
- A container's own filesystem is deleted with `docker rm`. The `docker-data/` folder is on the host, so it is **not** deleted. A new container mounting the same folder sees the same database.
- The path `/app/data` in the `-v` option must match `DATA_DIR`, otherwise Django would write the database to a place that is not mounted, and it would be lost.

## Data Persistence Test

1. Run the container (command above) and open <http://localhost:8080>.
2. Add a few tasks, edit one, mark one complete and delete one.
3. Check that the data is in the host folder:
   ```powershell
   Get-ChildItem docker-data
   docker exec todo-app ls -l /app/data
   ```
4. Stop and remove the container:
   ```powershell
   docker stop todo-app
   docker rm todo-app
   docker ps -a --filter name=todo-app      # nothing listed
   ```
5. Create a **new** container with the same volume:
   ```powershell
   docker run -d --name todo-app -p 8080:3000 -v "${PWD}/docker-data:/app/data" todo-app:v1
   ```
6. Open <http://localhost:8080>. The same tasks, with the same edited title and completed state, are still there. `docker logs todo-app` shows `No migrations to apply.`, because the database already existed.

## Useful Docker Commands

| Command | What it does |
|---|---|
| `docker build -t todo-app:v1 .` | Build the image from the Dockerfile |
| `docker images` | List images |
| `docker run -d --name todo-app -p 8080:3000 -v "${PWD}/docker-data:/app/data" todo-app:v1` | Create and start a container |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers, including stopped ones |
| `docker logs todo-app` | Show the container's output (migrations, Gunicorn, requests) |
| `docker logs -f todo-app` | Follow the logs live |
| `docker exec todo-app ls -l /app/data` | Run a command inside the running container |
| `docker exec -it todo-app sh` | Open a shell inside the container |
| `docker exec -it todo-app python manage.py createsuperuser` | Create an admin user |
| `docker stop todo-app` | Stop the container |
| `docker start todo-app` | Start a stopped container again |
| `docker rm todo-app` | Remove the container (data in `docker-data/` stays) |
| `docker rmi todo-app:v1` | Remove the image |

---

## Submission Evidence

All screenshots were taken by me on my laptop (Windows 11, VS Code terminal with PowerShell, Docker Desktop, Brave browser) on 1 December 2026. They are in [`screenshot/`](screenshot/).

### Evidence checklist

| Required evidence | Screenshots |
|---|---|
| 1. Successful Docker image build | [01](#1-successful-docker-image-build), [02](#1-successful-docker-image-build) |
| 2. Running container (`docker ps`) | [03, 04, 05](#2-running-container) |
| 3. Application running in the browser | [06 – 11](#3-application-running-in-the-browser) |
| 4. Data stored in `docker-data/` | [12, 13, 14](#4-data-stored-in-docker-data) |
| 5. Container stopped and removed | [16](#5-container-stopped-and-removed) |
| 6. New container created | [19](#6-new-container-created) |
| 7. Data available after recreating the container | [20, 21, 22](#7-data-available-after-recreating-the-container) |

| Required command | Screenshot |
|---|---|
| `docker build` | 01 |
| `docker run` | 03, 19 |
| `docker ps` | 04, 19 |
| `docker logs` | 05, 20 |
| `docker stop` | 16 |
| `docker rm` | 16 |
| `docker exec` | 13, 14, 21 |

### 0. Docker is installed and running

`docker version` shows both the Docker client and the Docker Desktop server (engine).

![docker version](screenshot/00-docker-version.png)

### 1. Successful Docker image build

`docker build --no-cache -t todo-app:v1 .` runs all 7 Dockerfile steps: base image, `WORKDIR`, copy `requirements.txt`, `pip install`, copy source, `collectstatic`, create `/app/data`. It finishes with `naming to docker.io/library/todo-app:v1`.

![docker build](screenshot/01-docker-build.png)

`docker images todo-app` shows the image `todo-app:v1`.

![docker images](screenshot/02-docker-images.png)

### 2. Running container

`docker run -d --name todo-app -p 8080:3000 -v "${PWD}/docker-data:/app/data" todo-app:v1` creates and starts the container and prints its ID.

![docker run](screenshot/03-docker-run.png)

`docker ps` shows the container **Up**, with the port mapping `0.0.0.0:8080->3000/tcp`. The container ID is `6ba6e2d093a1`.

![docker ps](screenshot/04-docker-ps.png)

`docker logs todo-app` on the first start: `migrate` creates the tables in the new database (`Applying todo.0001_initial... OK`), then Gunicorn is `Listening at: http://0.0.0.0:3000`.

![docker logs - first start](screenshot/05-docker-logs-first-start.png)

### 3. Application running in the browser

The app at <http://localhost:8080> with an empty database.

![App - empty](screenshot/06-app-empty.png)

**Create:** adding a task with the "Add a Task" form.

![App - add task](screenshot/07-app-add-task.png)

**View:** four tasks created, newest first.

![App - task list](screenshot/08-app-task-list.png)

**Update:** editing the title of "Write Docker file for To-Do app" to "Write Docker file for **Django** To-Do app".

![App - edit task](screenshot/09-app-edit-task.png)

**Complete:** the edited task marked complete (crossed out, button now says "Mark Incomplete").

![App - task completed](screenshot/10-app-task-completed.png)

**Delete:** the confirmation box when deleting "Temporary task to delete", and the list after deleting it (3 tasks left).

![App - delete confirmation](screenshot/11a-app-delete-confirm.png)

![App - after delete](screenshot/11-app-after-delete.png)

### 4. Data stored in `docker-data/`

`Get-ChildItem docker-data` on the host shows `db.sqlite3`, the database the container writes to.

![docker-data folder](screenshot/12-docker-data-folder.png)

`docker exec todo-app ls -la /app/data` shows the same file inside the container. `/app/data` and `docker-data/` are the same folder.

![docker exec - /app/data](screenshot/13-docker-exec-data-folder.png)

`docker exec` with a Django shell command lists the tasks stored in the database.

![docker exec - tasks before](screenshot/14-docker-exec-tasks-before.png)

### 5. Container stopped and removed

`docker stop todo-app`, `docker rm todo-app`, then `docker ps -a --filter name=todo-app` lists no container.

![Container stopped and removed](screenshot/16-container-stopped-removed.png)

### 6. New container created

The same `docker run` command with the same volume creates a **new** container. `docker ps` shows the new container ID `75ae9cd08f7f`, different from the first one (`6ba6e2d093a1`).

![New container created](screenshot/19-new-container-created.png)

### 7. Data available after recreating the container

`docker logs todo-app` shows `No migrations to apply.`: the new container found the existing database in `docker-data/`.

![docker logs - after recreate](screenshot/20-docker-logs-after-recreate.png)

`docker exec` lists the same 3 tasks as before: `2 True Write Docker file for Django To-Do app`, `3 False Map docker-data folder as volume`, `4 False Test data persistence`.

![docker exec - tasks after](screenshot/21-docker-exec-tasks-after.png)

The browser shows the same 3 tasks, with the edited title and the completed task still crossed out.

![App - data after recreate](screenshot/22-app-data-after-recreate.png)

**Result:** the data survived `docker stop`, `docker rm` and a new `docker run`, because the database is stored in the mounted `docker-data/` folder on the host, not inside the container.

---

<div align="center">

[Lab Index](../README.md) | [Repository Home](../../README.md)

</div>
