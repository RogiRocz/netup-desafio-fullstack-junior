# Desafio técnico: Gestão e aprovação de despesas corporativas

Repositório inicial (scaffold) para o desafio de **Full Stack Júnior**. Você recebe a
estrutura pronta, a configuração do ambiente e os **testes de aceitação**. Sua tarefa é
implementar o sistema: a API de despesas (regras de negócio) e o frontend.

Enunciado completo do desafio: [docs/Netup_Desafio_Tecnico_Full_Stack_Junior.pdf](docs/Netup_Desafio_Tecnico_Full_Stack_Junior.pdf)

## O que você vai construir

Um sistema de gestão e aprovação de despesas corporativas com dois perfis:

- **Colaborador** (`employee`): cria despesas, vê somente as próprias e edita ou exclui enquanto a despesa estiver pendente.
- **Gestor** (`manager`): vê todas as despesas, aprova ou reprova (com justificativa) e acompanha o dashboard.

Cada despesa tem título, descrição, valor, categoria, solicitante, data de criação, status
(`pendente`, `aprovada` ou `reprovada`), justificativa de reprovação e data de aprovação.

### Regras de negócio

| Código | Regra |
|---|---|
| BR01 | Toda despesa é criada como pendente. |
| BR02 | Valor menor ou igual a zero é proibido. |
| BR03 | Somente o gestor aprova ou reprova. |
| BR04 | Despesa aprovada ou reprovada não pode ser editada, excluída nem receber nova decisão. |
| BR05 | Reprovação exige justificativa. |
| BR06 | Colaborador não acessa despesas de outros colaboradores. |
| BR07 | Orçamento mensal de R$ 10.000,00. Não é possível aprovar acima do saldo. |
| BR08 | Somente despesas aprovadas consomem o orçamento, no mês da aprovação. |
| BR09 | Todas as regras são garantidas no backend. |

### Dashboard (API)

- Total de despesas solicitadas
- Valor total pendente
- Valor total aprovado no mês
- Valor total reprovado
- Saldo disponível do mês

### Frontend

- Login
- Dashboard do gestor
- Listagem de despesas com filtro por status
- Formulário de despesa
- Aprovar e reprovar (gestor)
- Editar e excluir despesas pendentes (colaborador)
- Mensagens de sucesso e de erro, e indicadores de carregamento (loading)

## Estrutura do repositório

```
apps/
  api/        Projeto Django (uv): config/, expenses/ (a implementar), accounts/ (pronto)
  web/        React + Vite + TypeScript: src/{api,pages,components,hooks}
docs/
  Netup_Desafio_Tecnico_Full_Stack_Junior.pdf   Enunciado do desafio
infra/
  compose.dev.yml   PostgreSQL, Redis, API e frontend com healthchecks
tests/
  acceptance/       Testes de aceitação das regras de negócio
CONTRACT.md         Contrato da API (leia antes de começar)
Makefile            Atalhos: up, down, test, test-acceptance, seed
```

O que já está pronto: configuração do Django (SQLite por padrão, PostgreSQL via
variáveis de ambiente), autenticação JWT, o comando `seed_users`, o cliente HTTP e as
páginas stub do frontend, o `docker compose` e os testes de aceitação.

O que você deve implementar:

1. **Backend** (`apps/api/expenses/`): model `Expense`, migrações, serializers, permissões,
   views e rotas conforme `CONTRACT.md`, incluindo as regras BR01 a BR09.
2. **Frontend** (`apps/web/src/`): páginas, chamadas à API e fluxo de autenticação.
   Os arquivos têm comentários `TODO` indicando o que falta.
3. **Testes**: escreva testes unitários no próprio app (`apps/api/expenses/tests/`).
   Os testes de aceitação já existem e devem passar ao final.

## Como subir o ambiente

### Opção 1: Docker (recomendado)

Pré-requisitos: Docker com Compose, GNU Make.

```bash
make up        # sobe postgres, redis, api (porta 8000) e web (porta 5173)
make migrate   # aplica as migrações
make seed      # cria grupos e usuários de demonstração
```

- API: <http://localhost:8000> (documentação em `/api/docs/`)
- Frontend: <http://localhost:5173>
- Parar tudo: `make down`
- Se alguma porta já estiver em uso, troque a porta no host com as variáveis
  `POSTGRES_HOST_PORT`, `REDIS_HOST_PORT`, `API_HOST_PORT` e `WEB_HOST_PORT`.
  Exemplo: `POSTGRES_HOST_PORT=5433 REDIS_HOST_PORT=6380 make up`

### Opção 2: local (sem Docker)

Pré-requisitos: Python 3.14 (ou 3.12+), [uv](https://docs.astral.sh/uv/), Node 24.

```bash
make install       # uv sync em apps/api e npm install em apps/web
cd apps/api
cp .env.example .env   # opcional; sem POSTGRES_HOST o banco é SQLite (db.sqlite3)
uv run python manage.py migrate
uv run python manage.py seed_users
uv run python manage.py runserver      # http://localhost:8000
```

Em outro terminal, para o frontend:

```bash
cd apps/web
cp .env.example .env   # define VITE_API_URL
npm run dev            # http://localhost:5173
```

## Credenciais de demonstração

Criadas por `make seed` (ou `seed-local`). Senha de todos: **`password123`**

| Usuário | Papel (`role` retornado por `/api/auth/me/`) |
|---|---|
| `manager1` | Gestor (`manager`) |
| `employee1` | Colaborador (`employee`) |
| `employee2` | Colaborador (`employee`) |

Os grupos Django se chamam `manager` e `employee`, e definem o papel do usuário.

Teste rápido da autenticação:

```bash
curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"manager1","password":"password123"}'
```

## Como rodar os testes

```bash
make test-acceptance   # testes de aceitação (tests/acceptance)
make test-required     # apenas os testes exigidos pelo PDF do desafio
make test-api          # testes unitários do app expenses (os seus)
make test              # test-api + test-acceptance
```

Os testes de aceitação usam o banco de teste isolado do pytest-django (SQLite em memória,
ou PostgreSQL se `POSTGRES_HOST` estiver definido). Eles chamam a API por URL. Os testes de
autenticação já passam. Os demais falham até você implementar as despesas, e devem passar
ao final, com as regras implementadas corretamente.

Os arquivos de teste ficam em `tests/acceptance/` (`test_auth.py`, `test_creation.py`,
`test_budget.py`, `test_dashboard.py`, `test_permissions.py`, `test_workflow.py`), com
funções auxiliares em `acceptance_helpers.py` e fixtures em `conftest.py`.

Os testes são marcados por tema, com as marcas do pytest:

- `required`: exigidos pelo PDF do desafio
- `auth`: autenticação JWT
- `creation`: criação de despesas (BR01, BR02 e BR09)
- `permissions`: permissões por papel e por dono da despesa (BR03 e BR06)
- `workflow`: fluxo de aprovação, reprovação e imutabilidade (BR04 e BR05)
- `budget`: orçamento mensal e saldo (BR07 e BR08)
- `dashboard`: indicadores do dashboard do gestor

Os testes exigidos pelo PDF têm a marca `required`:

- colaborador não aprova nem reprova (403)
- despesa aprovada não pode ser editada (400, 403 ou 409)
- aprovação acima do saldo é recusada (400 ou 409)

## Entrega

- Mantenha a estrutura de pastas e o contrato de `CONTRACT.md`. Os testes dependem dele.
