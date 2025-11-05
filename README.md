# Sistema de Vendas - Django

Sistema de gestão de vendas desenvolvido em Django 4.2, migrado do sistema legado Java Swing e integrado a um banco MySQL executado via Docker.

## Tecnologias

- Python 3.10+
- Django 4.2
- MySQL 8.0 (container Docker)
- Bootstrap 5
- jQuery
- Docker & Docker Compose

## Requisitos

- Python 3.10 ou superior
- Docker Desktop com Docker Compose
- pip
- Git
- Microsoft C++ Build Tools (compilação do `mysqlclient`)

## Guia de Configuração

### 1. Clonar o repositório

```powershell
git clone <repository-url>
cd Sistema-Vendas-Legado
```

### 2. Criar o ambiente virtual

```powershell
python -m venv venv
```

### 3. Ativar o ambiente virtual

```powershell
.\venv\Scripts\Activate.ps1
```

Caso apareça erro de política de execução:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 4. Instalar as dependências Python

```powershell
pip install -r requirements.txt
```

### 5. Configurar variáveis de ambiente

Copie o arquivo de exemplo:

```powershell
Copy-Item .env.example .env
```

Edite o `.env` (utilize as credenciais padrão do container Docker caso não tenha ajustes específicos):

```
DB_NAME=BDVENDAS
DB_USER=usuario
DB_PASSWORD=123
DB_HOST=127.0.0.1
DB_PORT=3306
```

### 6. Subir o MySQL com Docker

```powershell
docker-compose up -d
```

O compose irá construir a imagem, criar o volume persistente e inicializar o banco com o schema legado. Aguarde cerca de 1 minuto até que o serviço esteja pronto:

```powershell
docker-compose logs -f mysql
```

Pressione `Ctrl+C` após visualizar a mensagem `ready for connections`.

### 7. Aplicar migrações

```powershell
python manage.py migrate
```

### 8. Criar um superusuário

```powershell
python manage.py createsuperuser
```

### 9. Coletar arquivos estáticos (opcional para desenvolvimento)

```powershell
python manage.py collectstatic --noinput
```

### 10. Executar o servidor de desenvolvimento

```powershell
python manage.py runserver
```

### 11. Acessar a aplicação

- Sistema: http://localhost:8000
- Admin: http://localhost:8000/admin

## Testes e Fluxo de Desenvolvimento

```powershell
# Criar novas migrações
python manage.py makemigrations

# Executar testes automatizados
python manage.py test

# Shell interativo Django
python manage.py shell

# Carregar dados de exemplo
python manage.py loaddata fixtures/sample_data.json
```

## Gerenciamento do Docker

```powershell
# Iniciar banco
docker-compose up -d

# Parar banco
docker-compose down

# Ver logs
docker-compose logs -f mysql

# Abrir shell MySQL
docker-compose exec mysql mysql -u usuario -p123 BDVENDAS

# Backup do banco
docker-compose exec mysql mysqldump -u usuario -p123 BDVENDAS > backup.sql

# Restaurar backup
Get-Content backup.sql | docker-compose exec -T mysql mysql -u usuario -p123 BDVENDAS

# Resetar dados
docker-compose down -v
docker-compose up -d
```

O volume nomeado `mysql_data` garante a persistência entre reinicializações. Para um reset completo utilize o bloco "Resetar dados" acima.

## Solução de Problemas

- **Erro ao importar `crispy_forms`** → Instale `crispy-bootstrap5` com `pip install crispy-bootstrap5`.
- **Falha de conexão com o banco** → Confirme se o container está ativo (`docker-compose ps`), valide o `.env` e aguarde a inicialização completa registrada nos logs.
- **Arquivos estáticos ausentes** → Execute `python manage.py collectstatic --noinput`.
- **Permissões no Windows** → Rode o PowerShell como administrador ou ajuste a política com `Set-ExecutionPolicy RemoteSigned`.

## Arquitetura

Aplicação web seguindo o padrão MVT (Model-View-Template) do Django.

### Apps Django

- **core**: funcionalidades centrais, autenticação, dashboard
- **customers**: gestão de clientes
- **suppliers**: gestão de fornecedores
- **inventory**: gestão de produtos e estoque
- **sales**: gestão de vendas e itens
- **accounts**: gestão de funcionários e usuários

### Fluxo MVT

```
Model (models.py) → View (views.py) → Template (templates/)
                ↓
            Database (MySQL)
```

## Funcionalidades

- ✅ Autenticação de usuários
- ✅ Dashboard com estatísticas
- ✅ CRUD de Clientes
- ✅ CRUD de Fornecedores
- ✅ CRUD de Produtos
- ✅ CRUD de Funcionários
- ✅ Gestão de Vendas
- ✅ Controle de Estoque
- ✅ Histórico de Vendas
- ✅ Relatórios
- ✅ Integração com WebService de CEP

## Estrutura do Projeto

```
Sistema-Vendas-Legado/
├── accounts/
├── config/
├── core/
├── customers/
├── docker/
│   └── mysql/
├── inventory/
├── sales/
├── suppliers/
├── static/
├── templates/
├── manage.py
└── README.md
```

## Diferenças em relação ao sistema legado

| Aspecto | Java Swing | Django |
|---------|-----------|--------|
| Interface | Desktop (Swing) | Web (HTML/CSS/JS) |
| Padrão | 3-tier (View→DAO→DB) | MVT (Model-View-Template) |
| Persistência | JDBC + SQL direto | Django ORM |
| Autenticação | Custom | Django Auth |
| Validação | Manual | Django Forms |
| Roteamento | N/A | URL patterns |

## Licença

Projeto educacional - Eng. Software - 4° Período - Grupo 2 - Biopark


## Erros ao executar migrations

Guia de Migração: Banco de Dados Legado para Django
Processo para sincronizar um schema MySQL pré-existente com um projeto Django que já possui migrações.

Passo 1: Dependência de Autenticação MySQL
Resolve o erro de autenticação com MySQL 8+.

Sintoma: RuntimeError: 'cryptography' package is required...

Solução: Instalar a dependência.

Bash

pip install cryptography
Passo 2: Conflito de Tabela Existente
Resolve o erro migrate ao tentar criar tabelas que já existem.

Sintoma: OperationalError: (1050, "Table 'tb_produtos' already exists")

Causa: A migração 0001_initial tenta criar tb_produtos, que já existe no schema legado.

Solução: "Fingir" (fake) a aplicação da migração inicial problemática.

Bash

python manage.py migrate inventory 0001 --fake
Resultado: Migração 0001 marcada como FAKED no DB. O conflito 1050 é resolvido.

Passo 3: Sincronização de Schema (Model vs. DB)
Corrige a de-sincronização de colunas entre os models.py e o banco de dados real.

Sintoma: OperationalError: (1054, "Unknown column 'tb_produtos.estoque_minimo' in 'field list'")

Causa: O Django (devido ao --fake do Passo 2) assume que estoque_minimo existe, mas a coluna não está no banco de dados legado.

Solução: Forçar o Django a gerar migrações de "remoção" e "adição" para sincronizar o schema.

3.A: Gerar Migração de "Remoção" (Fictícia)
Comentar o campo estoque_minimo em:

inventory/models.py (na class Produto)

inventory/forms.py (na class ProdutoForm)

inventory/admin.py (na class ProdutoAdmin)

Gerar a migração de remoção:

Bash

python manage.py makemigrations inventory
Saída: 0003_remove_produto_estoque_minimo.py

3.B: Gerar Migração de "Adição" (Real)
Descomentar o campo estoque_minimo nos três arquivos (models.py, forms.py, admin.py).

Gerar a migração de adição:

Bash

python manage.py makemigrations inventory
Saída: 0004_produto_estoque_minimo.py

3.C: Aplicar Migrações
Agora, a fila de migração (0003_remove, 0004_add) falhará ao tentar remover uma coluna que não existe.

Sintoma: OperationalError: (1091, "Can't DROP 'estoque_minimo'; check that column/key exists")

Solução: "Fingir" a migração 0003 e aplicar a 0004 de verdade.

"Fingir" a migração de remoção:

Bash

python manage.py migrate inventory 0003 --fake
Aplicar a migração de adição (real):

Bash

python manage.py migrate
Saída: Applying inventory.0004_produto_estoque_minimo... OK

Conclusão
O schema do banco de dados legado está agora sincronizado com os modelos do Django. A coluna estoque_minimo foi criada e o erro (1054) Unknown column está resolvido.

Bash

python manage.py runserver