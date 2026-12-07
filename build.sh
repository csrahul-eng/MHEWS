#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r req.txt

python manage.py collectstatic --no-input
python manage.py migrate
python init_demo_data.py
