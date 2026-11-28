# Deploying PesaTrack to PythonAnywhere

PythonAnywhere suits this project because it keeps the SQLite database file between restarts. Replace `yourusername` with your PythonAnywhere username everywhere below.

## 1. Get the code onto the server

Open a **Bash console** on PythonAnywhere and run:

```bash
git clone https://github.com/KeittahSewe/IAP-Final-Project.git
cd IAP-Final-Project
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If the repo is private, GitHub will ask for a username and a personal access token (not your password).

## 2. Create the web app

1. Go to the **Web** tab and click **Add a new web app**
2. Pick **Manual configuration** (not the Django option) and the newest Python version offered
3. Under **Virtualenv**, enter `/home/yourusername/IAP-Final-Project/venv`
4. Under **Source code**, enter `/home/yourusername/IAP-Final-Project`

## 3. Edit the WSGI file

On the Web tab, click the WSGI configuration file link. Delete everything in it and paste:

```python
import os
import sys

path = "/home/yourusername/IAP-Final-Project"
if path not in sys.path:
    sys.path.append(path)

os.environ["DJANGO_SETTINGS_MODULE"] = "pesatrack.settings"
os.environ["DJANGO_SECRET_KEY"] = "paste-a-long-random-key-here"
os.environ["DJANGO_DEBUG"] = "False"
os.environ["DJANGO_ALLOWED_HOSTS"] = "yourusername.pythonanywhere.com"

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

Make a secret key in the Bash console with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## 4. Set up the database and static files

Back in the Bash console (inside the project folder, with the venv active):

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

## 5. Go live

On the Web tab, turn on **Force HTTPS**, then click **Reload**. The app is now at `https://yourusername.pythonanywhere.com`.

## Updating after new pushes

```bash
cd ~/IAP-Final-Project
source venv/bin/activate
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Then click **Reload** on the Web tab.

## Other hosts

`gunicorn` is in `requirements.txt`, so hosts like Render or Railway can start the app with:

```bash
gunicorn pesatrack.wsgi
```

On those hosts the disk is usually wiped on every deploy, so you'd switch SQLite for a hosted PostgreSQL database first.
