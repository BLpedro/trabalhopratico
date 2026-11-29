# Roteiro e Conteúdo dos Slides — Apresentação Final (Máx. 10 minutos)

> **Dica:** Você pode montar os slides no Google Slides / PowerPoint / Canva usando exatamente os blocos abaixo e exportar em `.pdf` para entrega no Canvas. Tempo sugerido: ~50 segundos por slide.

---

## Slide 1 — Capa
- **Título:** Gerenciamento de Configuração e Pipeline CI/CD com CircleCI
- **Subtítulo:** Projeto TaskFlow — Gestão de Projetos e Tarefas
- **Disciplina:** Gerência de Configuração e Evolução de Software
- **Equipe:** `[Nome dos Integrantes]`
- **Tempo:** ~30s

---

## Slide 2 — O Sistema Desenvolvido (TaskFlow)
- **Objetivo:** API REST + Painel Web para gerenciar membros, projetos, tarefas e indicadores de progresso.
- **Atendimento aos requisitos do projeto:**
  - **Arquitetura modular em camadas:** API (`FastAPI`) -> Serviços -> Repositórios -> SQLite.
  - **Volume estrutural:** 19 arquivos de código-fonte/configuração, mais de 15 classes e mais de 45 métodos/funções.
  - **Testabilidade:** Separação clara de responsabilidades permitindo testes unitários, de integração e de aceitação.
- **Tempo:** ~1 min

---

## Slide 3 — Tecnologias Utilizadas
- **Linguagem & Framework:** Python 3.12, FastAPI, Pydantic, Uvicorn.
- **Persistência:** SQLite com integridade referencial (`PRAGMA foreign_keys = ON`).
- **Build & Empacotamento:** `setuptools`, `python -m build` (`.whl` e `.tar.gz`), Docker (`python:3.12-slim`).
- **Qualidade & Testes:** `pytest`, `TestClient`, `httpx`.
- **Controle de Versão & CI/CD:** Git, GitHub e **CircleCI 2.1**.
- **Tempo:** ~45s

---

## Slide 4 — Plano de Gerenciamento de Configuração (PGCS)
- **Itens de Configuração (ICs):** Código-fonte (`src/`), suítes de testes (`tests/`), manifestos de build (`pyproject.toml`, `requirements.txt`), pipeline (`.circleci/config.yml`), empacotamento (`Dockerfile`, `scripts/deploy_docker.sh`) e documentação (`docs/`).
- **Versionamento e Ramificações:**
  - `main`/`master` protegida como ramificação principal de entrega;
  - `feature/*` e `fix/*` para desenvolvimento;
  - Versionamento Semântico (`v1.0.0`) e rastreabilidade por commit SHA (`CIRCLE_SHA1`).
- **Controle de Mudanças (CCB):** Pull Requests + revisão por pares + gate obrigatório do pipeline CircleCI.
- **Linhas de Base (Baselines):** BL-01 (Arquitetura/PGCS) -> BL-02 (Núcleo + Testes) -> BL-03 (CI CircleCI) -> BL-04 (Release Docker v1.0.0).
- **Tempo:** ~1 min 15s

---

## Slide 5 — Arquitetura do Pipeline no CircleCI
*(Inclua um diagrama visual do fluxo abaixo)*

```
Commit na branch main/master
        │
        ▼
[1. Etapa de Commit]
   commit-build (compileall + python -m build -> dist/)
        ├──► unit-tests (pytest tests/unit)
        └──► integration-tests (pytest tests/integration)
                │
                ▼
[2. Etapa de Teste de Aceitação]
   acceptance-tests (servidor uvicorn real + SLA < 500ms)
                │
                ▼
[3. Etapa de Lançamento]
   release-docker (docker build + smoke test /health + push/artefato)
```

- **Gatilho:** `filters: branches: only: [main, master]` em todos os jobs do workflow `ci-cd-main`.
- **Otimizações:** Cache de virtualenv (`restore_cache` / `save_cache`), workspace compartilhado (`persist_to_workspace`) e paralelismo entre testes de unidade e integração.
- **Tempo:** ~1 min 15s

---

## Slide 6 — Etapa de Commit: Build, Unidade e Integração
- **Job `commit-build`:**
  - Valida sintaxe com `python -m compileall -q src`.
  - Empacota `.whl` e `.tar.gz` via `python -m build` e publica em `store_artifacts`.
- **Job `unit-tests`:**
  - Testa regras de domínio isoladas: máquina de estados das tarefas (`TODO -> IN_PROGRESS -> REVIEW -> DONE`), validação de e-mail único e cálculo de backlog ponderado.
- **Job `integration-tests`:**
  - Testa persistência real no SQLite (incluindo `ON DELETE CASCADE`) e integração completa dos endpoints REST via `TestClient`.
- **Tempo:** ~1 min

---

## Slide 7 — Etapa de Teste de Aceitação
- **Job `acceptance-tests`:** Executa somente após aprovação simultânea dos testes unitários e de integração.
- **Teste Funcional E2E (`tests/acceptance/test_e2e_acceptance.py`):**
  - Sobe uma instância real do servidor `uvicorn` em porta livre.
  - Simula a jornada completa do usuário: acesso ao painel HTML `/`, cadastro de membro, criação de projeto, criação e conclusão de tarefas e validação de status `100%`.
- **Teste Não Funcional:**
  - Garante que o tempo de resposta da página principal atende ao SLA definido (`< 500 ms`) e trata corretamente erros `404`.
- **Tempo:** ~1 min

---

## Slide 8 — Etapa de Lançamento (Container Docker)
- **Job `release-docker`:** Utiliza `setup_remote_docker` com cache de camadas e executa `scripts/deploy_docker.sh`.
- **Empacotamento:** Gera imagem enxuta baseada em `python:3.12-slim` expondo a porta `8000` com `HEALTHCHECK` nativo.
- **Validação Pré-Entrega (*Smoke Test*):** Sobe o container gerado no próprio CI e consulta `/health` antes de liberar a imagem.
- **Entrega:** Tagueia com `${CIRCLE_SHA1:0:7}` e `latest` e publica no Docker Hub (ou disponibiliza `.tar` nos artefatos do CircleCI).
- **Tempo:** ~1 min

---

## Slide 9 — Demonstração / Evidências de Execução
*(Substitua por prints reais após conectar o repositório ao CircleCI)*
- Print 1: Workflow `ci-cd-main` verde no painel do CircleCI mostrando os 5 jobs (`commit-build`, `unit-tests`, `integration-tests`, `acceptance-tests`, `release-docker`).
- Print 2: Aba **Tests** do CircleCI exibindo resultados JUnit XML e aba **Artifacts** com `.whl`/imagem Docker.
- Print 3: Aplicação TaskFlow rodando no navegador (`/`) ou container local.
- **Tempo:** ~1 min 15s

---

## Slide 10 — Lições Aprendidas e Conclusão
- **Importância das Linhas de Base e Automação:** Padronizar build e testes elimina o problema de "funciona na minha máquina".
- **Feedback Rápido com Paralelismo:** Executar testes unitários e de integração em paralelo no CircleCI reduz o tempo total da etapa de commit.
- **Smoke Test no Container:** Validar `/health` dentro do container recém-criado evita entregar imagens quebradas por falta de dependências ou variáveis de ambiente.
- **Segurança e Segredos no CI/CD:** Credenciais de registro (Docker Hub) devem ficar isoladas em *Environment Variables* no painel do CircleCI, nunca no repositório.
- **Conclusão:** O pipeline implementado assegura qualidade contínua, rastreabilidade e entrega automatizada alinhada ao PGCS.
- **Tempo:** ~1 min
