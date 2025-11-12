import django
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.db import connection

cols = []
with connection.cursor() as c:
    c.execute("SHOW COLUMNS FROM tb_produtos LIKE 'estoque_minimo';")
    cols = c.fetchall()

if cols:
    print('Column estoque_minimo already exists.')
else:
    print('Adding column estoque_minimo...')
    with connection.cursor() as c:
        c.execute("ALTER TABLE tb_produtos ADD COLUMN estoque_minimo INT DEFAULT 10;")
    print('Done.')
