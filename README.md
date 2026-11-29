# TaskFlow — Sistema de Gestão de Projetos e Pipeline CI/CD com CircleCI

Aplicação web e API REST desenvolvida em **Python (FastAPI + SQLite)** para o Trabalho Prático 1 da disciplina de **Gerência de Configuração e Evolução de Software**, utilizando **CircleCI** como plataforma de Integração Contínua (CI) e Entrega Contínua (CD).

## Estrutura do Projeto

- `src/taskflow/`: código-fonte modular da aplicação (`config`, `database`, `exceptions`, `models`, `schemas`, `repositories/`, `services/`, `api/`, `main.py`, `static/index.html`)
- `tests/unit/`: testes de unidade (regras de domínio, máquina de estados, serviços)
- `tests/integration/`: testes de integração (SQLite, integridade referencial, endpoints REST)
- `tests/acceptance/`: testes de aceitação automatizados (servidor Uvicorn real, jornada do usuário e SLA < 500 ms)
- `.circleci/config.yml`: definição completa do pipeline no CircleCI
- `scripts/deploy_docker.sh`: script de empacotamento, smoke test e publicação da imagem Docker
- `Dockerfile`: definição do container de produção
- `docs/`: Plano de Gerenciamento de Configuração e Roteiro de Slides da Apresentação

## Executando Localmente

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
```

### Build e Testes

```bash
# Compilação e empacotamento Python
python -m compileall -q src
python -m build

# Suítes de teste por etapa
pytest tests/unit
pytest tests/integration
pytest tests/acceptance
```

### Executar Aplicação

```bash
uvicorn taskflow.main:app --reload
```

Acesse `http://127.0.0.1:8000` para o painel web ou `http://127.0.0.1:8000/docs` para a documentação Swagger.

## Configuração no CircleCI

1. Crie um repositório no GitHub e faça `push` dos arquivos para a branch `main`.
2. No painel do [CircleCI](https://app.circleci.com/), conecte o repositório em **Projects -> Set Up Project** utilizando o arquivo `.circleci/config.yml`.
3. (Opcional para envio automático ao Docker Hub) Em **Project Settings -> Environment Variables**, adicione:
   - `DOCKERHUB_USERNAME`: seu usuário do Docker Hub
   - `DOCKERHUB_TOKEN`: seu Access Token do Docker Hub
4. A cada commit na branch `main`/`master`, o pipeline executará automaticamente:
   - **Etapa de Commit**: `commit-build` -> `unit-tests` e `integration-tests`
   - **Etapa de Teste de Aceitação**: `acceptance-tests`
   - **Etapa de Lançamento**: `release-docker` (build da imagem, smoke test de `/health` e push/artefato Docker)
