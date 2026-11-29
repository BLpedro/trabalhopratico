# Plano de Gerenciamento de Configuração de Software (PGCS)

**Projeto:** TaskFlow — Sistema de Gestão de Projetos e Tarefas  
**Disciplina:** Gerência de Configuração e Evolução de Software  
**Ferramenta de CI/CD:** CircleCI  
**Versão do Documento:** 1.0  
**Data:** 29/11/2026  

> **Nota para entrega:** Copie ou adapte o conteúdo abaixo para o modelo oficial do Google Docs disponibilizado pela disciplina, preenchendo os nomes dos integrantes da equipe na Seção 3, e exporte como `.pdf`.

---

## Histórico de Revisões

| Versão | Data | Descrição | Autor |
|---|---|---|---|
| 1.0 | 29/11/2026 | Versão inicial completa do Plano de Gerenciamento de Configuração | Equipe TaskFlow |

---

## 1. Introdução

### 1.1 Finalidade
Este Plano de Gerenciamento de Configuração de Software (PGCS) estabelece as diretrizes, processos, papéis, ferramentas e critérios de controle adotados no desenvolvimento, evolução, testes, empacotamento e entrega contínua do sistema **TaskFlow**. Seu objetivo é garantir a integridade, a rastreabilidade e a reprodutibilidade de todos os artefatos produzidos ao longo do ciclo de vida do projeto.

### 1.2 Escopo
Este plano aplica-se a todos os Itens de Configuração (ICs) do projeto **TaskFlow**, abrangendo:
- Código-fonte da aplicação Python/FastAPI e interface web (`src/taskflow/`);
- Suítes de testes automatizados de unidade, integração e aceitação (`tests/`);
- Arquivos de build, dependências e empacotamento (`pyproject.toml`, `requirements.txt`, `Dockerfile`, `.dockerignore`);
- Definição do pipeline de Integração Contínua e Entrega Contínua no CircleCI (`.circleci/config.yml` e `scripts/deploy_docker.sh`);
- Documentação técnica e plano de configuração (`README.md`, `docs/`).

### 1.3 Definições, Acrônimos e Abreviações
- **IC (Item de Configuração):** Artefato de software ou documentação colocado sob controle formal de versão.
- **Linha de Base (*Baseline*):** Conjunto consistente e validado de ICs congelado em um marco do projeto, servindo de referência estável para evolução.
- **CCB (*Change Control Board*):** Comitê de Controle de Mudanças responsável por avaliar e aprovar alterações de escopo ou impacto relevante.
- **CI (Integração Contínua):** Prática de integrar código frequentemente na ramificação principal, validando cada alteração com build e testes automatizados.
- **CD (Entrega Contínua):** Extensão da CI que automatiza o empacotamento e a disponibilização do software pronto para implantação.
- **CircleCI:** Plataforma de automação de CI/CD utilizada para orquestrar compilação, testes e geração de imagens Docker.

### 1.4 Referências
- Padrão IEEE 828 — *Standard for Configuration Management in Systems and Software Engineering*.
- Rational Unified Process (RUP) — Disciplina de Gerenciamento de Configuração e Mudança.
- Documentação oficial do CircleCI (`https://circleci.com/docs/`).
- Documentação oficial do Docker (`https://docs.docker.com/build/ci/`).

---

## 2. Gerenciamento de Configuração

### 2.1 Organização e Ferramentas (Ambiente de Configuração)
O ambiente de gerenciamento de configuração do projeto é composto pelas seguintes ferramentas:

| Categoria | Ferramenta | Finalidade |
|---|---|---|
| Controle de Versão | Git + GitHub | Rastreamento de alterações, branches e histórico de commits |
| Gerenciamento de Dependências e Build | Python 3.12, `pip`, `setuptools`, `build` | Compilação de bytecode e empacotamento `.whl` / `.tar.gz` |
| Testes Automatizados | `pytest`, `httpx`, `uvicorn` | Testes de unidade, integração e aceitação |
| Integração e Entrega Contínua | CircleCI (`.circleci/config.yml`) | Orquestração automática do pipeline a cada commit na branch principal |
| Empacotamento e Implantação | Docker + Docker Hub (`Dockerfile`, `scripts/deploy_docker.sh`) | Criação de container padronizado e entrega reproduzível |

### 2.2 Identificação dos Itens de Configuração (ICs)
Cada artefato controlado recebe identificação única via caminho no repositório Git e versionamento semântico (`MAJOR.MINOR.PATCH`):

| Código IC | Item de Configuração | Localização | Formato / Controle |
|---|---|---|---|
| IC-01 | Código-fonte da aplicação | `src/taskflow/**` | Arquivos `.py` e `.html` versionados no Git |
| IC-02 | Especificação de build e dependências | `pyproject.toml`, `requirements.txt` | Manifesto de pacotes com versões mínimas |
| IC-03 | Suítes de testes automatizados | `tests/unit/`, `tests/integration/`, `tests/acceptance/` | Scripts `pytest` versionados |
| IC-04 | Pipeline de CI/CD | `.circleci/config.yml` | Manifesto YAML v2.1 no CircleCI |
| IC-05 | Scripts e definição de container | `Dockerfile`, `.dockerignore`, `scripts/deploy_docker.sh` | Artefatos de empacotamento e deploy |
| IC-06 | Documentação e Plano de Configuração | `README.md`, `docs/Plano_Gerenciamento_Configuracao.md` | Documentos Markdown / PDF |

### 2.3 Estratégia de Ramificação e Versionamento
- **Ramificação Principal (`main`):** Contém exclusivamente código estável, testado e apto para lançamento. Commits diretos ou merges nesta ramificação disparam automaticamente o pipeline completo do CircleCI.
- **Ramificações de Funcionalidade (`feature/<nome>`):** Criadas a partir de `main` para o desenvolvimento de novas funcionalidades ou correções (`fix/<nome>`).
- **Convenção de Commits:** Uso de mensagens descritivas padronizadas (`feat:`, `fix:`, `test:`, `ci:`, `docs:`, `refactor:`).
- **Tags de Lançamento:** Releases estáveis são marcadas no Git com tags semânticas (`v1.0.0`) e associadas à imagem Docker pelo hash curto do commit (`${CIRCLE_SHA1:0:7}`) e `latest`.

### 2.4 Controle de Mudanças (CCB e Solicitações de Mudança)
O processo de solicitação e aprovação de mudanças segue o fluxo abaixo:
1. **Abertura da Solicitação:** Criação de uma *Issue* ou *Pull Request* no GitHub descrevendo motivação, ICs afetados e critérios de aceitação.
2. **Análise de Impacto:** Avaliação técnica quanto a impacto em regras de negócio, schema SQLite, cobertura de testes e tempo do pipeline.
3. **Aprovação (CCB / Revisão por Pares):** Pelo menos um revisor membro do CCB aprova o *Pull Request* após verificar conformidade com os padrões de código.
4. **Verificação Automatizada (CI Gate):** A mudança só é consolidada e liberada após aprovação em todas as etapas do pipeline CircleCI.

### 2.5 Auditorias de Configuração e Relatórios de Status
- **Auditoria Funcional:** Garantida automaticamente pelo CircleCI por meio dos relatórios JUnit XML (`store_test_results`) das suítes unitária, de integração e de aceitação.
- **Auditoria Física:** Verificada pela geração dos pacotes `.whl`/`.tar.gz` (`store_artifacts` em `dist/`) e pelo *smoke test* executado dentro do container Docker recém-construído antes da publicação.
- **Rastreabilidade:** Cada execução do CircleCI registra o hash do commit (`CIRCLE_SHA1`), autor, logs de build, resultados de testes e artefato gerado.

---

## 3. Papéis e Responsabilidades

| Papel (RUP) | Responsável (Preencher equipe) | Responsabilidades Principais |
|---|---|---|
| **Gerente de Configuração** | `[Integrante 1]` | Manter este PGCS atualizado, gerenciar repositório Git, tags, variáveis de ambiente no CircleCI e políticas de branch. |
| **Engenheiro de Build e DevOps (CI/CD)** | `[Integrante 2]` | Configurar e manter `.circleci/config.yml`, `Dockerfile`, `scripts/deploy_docker.sh` e registro Docker. |
| **Desenvolvedores** | `[Integrante 3 / Todos]` | Implementar funcionalidades em `src/taskflow/`, escrever testes de unidade/integração e abrir Pull Requests. |
| **Engenheiro de Qualidade / Testes (QA)** | `[Integrante 4]` | Definir e manter os testes de aceitação automatizados e auditar relatórios de execução no CircleCI. |
| **Comitê de Controle de Mudanças (CCB)** | `Todos os membros (revisão cruzada)` | Avaliar impacto de mudanças estruturais e aprovar alterações nas linhas de base. |

---

## 4. Linhas de Base (*Baselines*)

As linhas de base representam marcos congelados e validados ao longo do projeto:

| Linha de Base | Fase RUP | Critérios de Estabelecimento |
|---|---|---|
| **BL-01: Requisitos e Arquitetura Inicial** | Concepção / Elaboração | Definição do escopo do TaskFlow, modelo de dados SQLite, estrutura modular (`>= 10` arquivos/classes) e aprovação do PGCS v1.0. |
| **BL-02: Núcleo Funcional e Suíte de Testes** | Construção | Implementação completa das camadas de repositório, serviço e API REST + aprovação de 100% dos testes unitários e de integração. |
| **BL-03: Pipeline CircleCI e Aceitação** | Construção | Automação das etapas de Commit e Teste de Aceitação no `.circleci/config.yml` executando sem falhas na branch `main`. |
| **BL-04: Produto Empacotado (Release v1.0.0)** | Transição | Pipeline completo verde até a etapa de Lançamento com imagem Docker validada via *smoke test* em `/health` e publicada/arquivada. |

Qualquer modificação em uma linha de base estabelecida requer abertura de solicitação de mudança, atualização de testes e nova passagem integral pelo pipeline do CircleCI.

---

## 5. Pipeline de Implantação Automatizado (CircleCI)

O pipeline definido em `.circleci/config.yml` é disparado automaticamente em commits na ramificação principal (`main` ou `master`) e estruturado em três etapas sequenciais:

1. **Etapa de Commit (`commit-build`, `unit-tests`, `integration-tests`):**
   - `commit-build`: Restaura cache de dependências, instala pacotes no `.venv`, compila o código (`python -m compileall -q src`), empacota a distribuição Python (`python -m build`) e armazena os artefatos em `dist/`.
   - `unit-tests` e `integration-tests`: Executam em paralelo após o build, validando regras de negócio isoladas (`tests/unit`) e integração com SQLite e rotas FastAPI (`tests/integration`), reportando resultados em XML ao CircleCI.
2. **Etapa de Teste de Aceitação (`acceptance-tests`):**
   - Executada somente se os testes unitários e de integração forem aprovados.
   - Inicia um servidor real (`uvicorn`) e valida funcionalmente toda a jornada do usuário (`/` e fluxo completo de membros, projetos e tarefas) além do requisito não funcional de tempo de resposta inferior a 500 ms.
3. **Etapa de Lançamento (`release-docker`):**
   - Executada após aprovação nos testes de aceitação, utilizando `setup_remote_docker` com cache de camadas.
   - Executa `scripts/deploy_docker.sh`, que constrói a imagem Docker de produção (`Dockerfile`), sobe o container, realiza *smoke test* no endpoint `/health` e publica a imagem tagueada no Docker Hub (ou salva o arquivo `.tar` da imagem nos artefatos do CircleCI caso as credenciais de registro não estejam configuradas).
