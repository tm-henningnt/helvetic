#!/bin/sh
set -eu
umask 077

python -c '
import os
from pathlib import Path
from secrets import token_urlsafe

key = Path(os.environ.get("HELVETIC_DATA_DIR", "/data")) / "secret.key"
try:
    with key.open("x", encoding="ascii") as handle:
        handle.write(token_urlsafe(64))
except FileExistsError:
    pass
'
python manage.py migrate --noinput
exec "$@"
