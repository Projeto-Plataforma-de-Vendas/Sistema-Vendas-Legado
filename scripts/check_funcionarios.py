import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.db import connection
from accounts.models import Funcionario

print('DATABASE SETTINGS:', connection.settings_dict.get('NAME'))
print('TABLES CONTAIN tb_funcionarios?', 'tb_funcionarios' in connection.introspection.table_names())
print('Funcionario count:', Funcionario.objects.count())
last = Funcionario.objects.last()
print('Last funcionario:', repr(last))
if last:
    print('Fields:', last.pk, last.nome, last.cpf, last.email)
