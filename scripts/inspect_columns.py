import django
import django
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path so 'config' package is importable
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.db import connection

with connection.cursor() as c:
    c.execute("SHOW COLUMNS FROM tb_produtos;")
    rows = c.fetchall()

for r in rows:
    print(r)