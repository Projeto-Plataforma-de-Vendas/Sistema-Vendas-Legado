import os
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from accounts.models import Funcionario

f = Funcionario(
    nome='Teste Funcionario',
    rg='00.000.000-0',
    cpf='99999999999',
    email='teste@local',
    cargo='Dev',
    nivel_acesso='Usuario',
    telefone='(11) 0000-0000',
    celular='(11) 90000-0000',
    cep='00000-000',
    endereco='Rua Teste',
    numero=1,
    complemento='',
    bairro='Bairro',
    cidade='Cidade',
    estado='SP'
)
try:
    f.save()
    print('Saved: ', f.pk)
except Exception as e:
    print('Error saving:', e)

from django.db import connection
print('Tables contain tb_funcionarios?', 'tb_funcionarios' in connection.introspection.table_names())
print('Count after create:', Funcionario.objects.count())
print('Last:', Funcionario.objects.last())
