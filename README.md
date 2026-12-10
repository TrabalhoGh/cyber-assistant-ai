# Cyber Assistant AI

O Cyber Assistant AI ajuda equipes de suporte a triar chamados escritos em português. A partir de uma mensagem, sugere categoria, prioridade, assunto, sentimento e um rascunho de resposta. O atendente pode conferir uma prévia, registrar o chamado, consultar a fila e atualizar o status.

[Painel no Render](https://cyber-assistant-ai.onrender.com/dashboard) · [Saúde do serviço](https://cyber-assistant-ai.onrender.com/health) · [GitHub Actions](https://github.com/TrabalhoGh/cyber-assistant-ai/actions)

## Uma triagem em ação

> **Mensagem de exemplo:** “Fui cobrado duas vezes pela assinatura.”

| O que o painel sugere | O que o atendente faz |
| --- | --- |
| Categoria **Financeiro**, prioridade **Alta** e sentimento **Negativo** | Confere se a leitura da mensagem faz sentido. |
| Rascunho de resposta e sinalização para revisão | Ajusta a resposta e decide se registra o chamado. |
| Status **Pendente de revisão** ao registrar | Abre o chamado na fila e acompanha a resolução. |

[Seguir o roteiro de demonstração](#demonstração) · [Executar localmente](#executar-no-windows) · [Ver a arquitetura](#arquitetura-e-decisões-técnicas)

## Demonstração

Use um chamado fictício: **“Fui cobrado duas vezes pela assinatura.”** Com o classificador local, a prévia indica categoria financeira, prioridade alta, sentimento negativo e necessidade de revisão humana. A prévia não cria um registro.

```mermaid
sequenceDiagram
    actor Pessoa as Atendente
    participant Painel
    participant API as FastAPI
    participant Banco
    Pessoa->>Painel: Cola a mensagem e pede uma prévia
    Painel->>API: Classifica a mensagem
    API-->>Painel: Financeiro, prioridade alta e revisão humana
    Pessoa->>Painel: Registra o chamado
    Painel->>API: Cria o chamado
    API->>Banco: Salva como Pendente de revisão
    Pessoa->>Painel: Revisa a sugestão e atualiza o status
    Painel->>API: Em atendimento, depois Resolvido
    API->>Banco: Salva cada atualização
```

1. Em **Novo chamado**, cole o exemplo e clique em **Prévia**.
2. Clique em **Registrar chamado**. O chamado aparece na fila com sinalização para revisão.
3. Abra o registro, confira o rascunho sugerido e altere o status para **Em atendimento**. Ao concluir, marque como **Resolvido** e atualize a fila para conferir a gravação.

## Arquitetura e decisões técnicas

```mermaid
flowchart TD
    Painel["Painel web"] --> API["API FastAPI"]
    API --> Val["Validação com Pydantic"]
    Val --> Class["Serviço de classificação"]
    Class -->|IA configurada| OpenAI["OpenAI Responses API"]
    Class -->|Sem configuração| Local["Regras locais"]
    OpenAI -->|Falha ou saída inválida| Local
    API -->|Cria, consulta e atualiza| Storage["SQLAlchemy e banco de dados"]
```

| Escolha | Motivo |
| --- | --- |
| FastAPI e Pydantic | Validam entradas e saídas e disponibilizam documentação interativa em `/docs`. |
| Regras locais e OpenAI opcional | Permitem rodar a demonstração sem chave e manter a triagem durante falhas da API externa. A opção com IA usa Structured Outputs e valida o resultado antes de exibi-lo. |
| SQLAlchemy e Alembic | Mantêm as operações de persistência e as migrações versionadas. SQLite facilita o início local. O deploy usa PostgreSQL. |
| HTML, CSS e JavaScript | O FastAPI serve o painel, que consome a API na mesma origem e dispensa uma etapa de build de frontend. |
| Docker, Render e GitHub Actions | O contêiner aplica as migrações antes de iniciar. O CI verifica um fluxo básico em SQLite. |

Cada registro guarda a mensagem, os campos da triagem, o rascunho, o classificador usado, o status e as datas. O serviço de classificação fica em [`app/services/classifier.py`](app/services/classifier.py), as rotas em [`app/api/tickets.py`](app/api/tickets.py) e o painel em [`app/web/`](app/web/).

## Executar no Windows

Instale Python 3.14. Abra o PowerShell na pasta do repositório e execute:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar.ps1
```

O script cria o ambiente Python, instala as dependências na primeira execução e aplica a migração. Os chamados ficam em `cyber-assistant.sqlite`. Abra o [painel local](http://127.0.0.1:8000/dashboard) ou a [documentação da API](http://127.0.0.1:8000/docs).

Para usar PostgreSQL no lugar do SQLite, abra o Docker Desktop e execute:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar.ps1 -Postgres
```

Na primeira execução em modo PostgreSQL, o script cria `.env` a partir de [`.env.example`](.env.example) se necessário. Mantenha as credenciais existentes caso reutilize o volume e faça a porta em `DATABASE_URL` corresponder a `POSTGRES_PORT`. Cada modo tem seu próprio banco.

| Variável | Uso |
| --- | --- |
| `DATABASE_URL` | Conexão usada pela API e pelas migrações. O script define SQLite no modo padrão. |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT` | Configuração do PostgreSQL local via Docker Compose. |
| `OPENAI_API_KEY`, `OPENAI_MODEL` | Opção de classificação por IA. Configure os dois em `.env` e escolha um modelo compatível com Structured Outputs na Responses API. |
| `ENVIRONMENT`, `DASHBOARD_PASSWORD` | O modo `production` exige PostgreSQL e senha. O usuário do painel é `admin`. |

## Verificar o comportamento

O [workflow de CI](.github/workflows/ci.yml) aplica as migrações em SQLite, executa `alembic check` e verifica `/health`, `/dashboard`, a criação de um chamado e a listagem da fila. Consulte o [histórico das execuções](https://github.com/TrabalhoGh/cyber-assistant-ai/actions).

| Cenário | Resultado esperado |
| --- | --- |
| Prévia de cobrança duplicada em modo local | Categoria `financial`, prioridade `high`, revisão humana e nenhum registro novo. |
| Registro da cobrança e atualização do status | Registro começa em `pending_review`. A consulta ao chamado reflete as mudanças para `in_progress` e `resolved`. |
| OpenAI configurada e indisponível, ou saída inválida | As regras locais assumem, o campo `classifier` retorna `mock-v1` e a revisão humana é sinalizada. |
| Mensagem com menos de cinco caracteres | A API retorna HTTP `422`. |
| Painel ou API em produção sem credenciais | HTTP `401`. A rota `/health` é acessível e indica que o serviço está respondendo. |

Para reproduzir o fallback sem enviar dados a um provedor, simule uma falha de rede com a biblioteca padrão. Rode no PowerShell, na raiz do projeto, após instalar as dependências com o script de inicialização:

```powershell
@'
from unittest.mock import patch
from urllib.error import URLError

from app.core.config import Settings
from app.services import classifier

config = Settings(
    database_url="sqlite://", openai_api_key="fake-key", openai_model="fake-model"
)
with patch.object(classifier, "get_settings", return_value=config):
    with patch.object(classifier, "urlopen", side_effect=URLError("sem rede")):
        result = classifier.classify_ticket("Fui cobrado duas vezes pela assinatura.")
assert result.category.value == "financial"
assert result.classifier == "mock-v1"
assert result.requires_human_review
print("Fallback local e revisão humana confirmados.")
'@ | .\.venv\Scripts\python.exe -
```

## Segurança e limitações

| Risco | Controle atual e limite |
| --- | --- |
| Acesso à fila e aos chamados | O deploy usa autenticação HTTP Basic sobre HTTPS com um usuário compartilhado. O MVP ainda não oferece usuários individuais, papéis ou auditoria por atendente. |
| Instruções maliciosas em um chamado | O texto do cliente é tratado como conteúdo a classificar. O modelo recebe instruções para ignorar comandos no texto e a saída é validada. Isso reduz o risco, mas não elimina prompt injection. |
| Dados pessoais em mensagens | O texto original é armazenado no banco e, quando a OpenAI está habilitada, é enviado à API. O MVP não faz anonimização automática. Use dados fictícios na demonstração e mantenha as credenciais em `.env` ou nas variáveis do Render. |
| Sugestão errada ou prioridade inadequada | O atendente revisa o rascunho. Casos sinalizados entram na fila para revisão. A aplicação não envia respostas ao cliente, não estorna cobranças e não altera contas. |
| Qualidade e disponibilidade | As regras locais dependem de palavras-chave. O CI usa SQLite e regras locais. O endpoint `/health` verifica se a aplicação responde, sem consultar o banco. |

Próximos passos do projeto incluem contas por atendente, trilha de auditoria, proteção de dados antes do envio ao provedor e testes de integração com PostgreSQL no CI.

## Deploy no Render

O [`render.yaml`](render.yaml) configura um serviço web Docker gratuito na região Virginia. O Blueprint referencia o PostgreSQL `cyber-assistant-ai-db`, provisionado separadamente no mesmo workspace e na mesma região. O Render injeta `DATABASE_URL` pela referência ao banco e gera `DASHBOARD_PASSWORD`.

Para abrir o [painel publicado](https://cyber-assistant-ai.onrender.com/dashboard), use `admin` e a senha em **Render → serviço web → Environment → DASHBOARD_PASSWORD**. O banco gratuito da demonstração tem data de expiração no Render.
