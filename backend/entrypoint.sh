#!/bin/sh
set -e

echo "Waiting for postgres..."
until python -c "
import socket, os, sys
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    s.connect((os.environ.get('POSTGRES_HOST', 'db'), int(os.environ.get('POSTGRES_PORT', 5432))))
except OSError:
    sys.exit(1)
"; do
  sleep 1
done
echo "Postgres is up."

python manage.py migrate --noinput

python manage.py shell -c "
from django.contrib.auth import get_user_model
from apps.organizations.models import Organization
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    org, _ = Organization.objects.get_or_create(name='Demo Organization')
    User.objects.create_superuser('admin', '[email protected]', 'admin1234', organization=org)
    print('Superuser admin/admin1234 created')
"

exec python manage.py runserver 0.0.0.0:8000
