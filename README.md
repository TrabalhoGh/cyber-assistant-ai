# Cyber Assistant AI

Painel local de triagem de chamados com FastAPI, SQLAlchemy e Alembic.
Permite testar uma classificação, registrar chamados, consultar a fila e atualizar o status.
A resposta sugerida fica disponível para revisão do atendente.

## Iniciar no Windows

Instale Python 3.14. Abra o PowerShell na pasta extraída e execute:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar.ps1
```

Abra [o painel](http://127.0.0.1:8000/dashboard) ou a [documentação da API](http://127.0.0.1:8000/docs).
A inicialização instala as dependências na primeira execução, aplica a migração e usa SQLite.
O arquivo `cyber-assistant.sqlite` guarda os chamados entre execuções.

## Rodar com PostgreSQL

Abra o Docker Desktop e execute na pasta do projeto:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\iniciar.ps1 -Postgres
```

Na primeira execução, o script cria `.env` a partir do exemplo. Se você já usa um
volume PostgreSQL para este projeto, mantenha em `.env` as credenciais desse banco.
A porta de `DATABASE_URL` deve corresponder a `POSTGRES_PORT`.
Cada modo aponta para seu próprio banco.

## Classificação por IA (opcional)

Copie `.env.example` para `.env` se ainda precisar criá-lo. Preencha
`OPENAI_API_KEY` e `OPENAI_MODEL` com uma chave e um modelo compatível com
Structured Outputs na Responses API. A classificação envia o texto do chamado
à OpenAI quando configurada. Use dados fictícios na demonstração. Quando a
API externa falha, a classificação volta às regras locais e sinaliza revisão humana.

## Demonstração

Registre a mensagem “Fui cobrado duas vezes pela assinatura”. O chamado deve
aparecer como financeiro em revisão. Abra o chamado na fila, confira a resposta
sugerida e mude o status para “Em atendimento” ou “Resolvido”.

## Publicação no Render

1. Envie o código para um repositório GitHub e conecte-o como um Blueprint no Render.
2. Informe `DATABASE_URL` de um PostgreSQL externo, com TLS conforme o provedor.
3. Depois do deploy, abra `/dashboard` na URL HTTPS do serviço. Use o usuário
   `admin` e a senha gerada em `DASHBOARD_PASSWORD` no painel do Render.

O Blueprint usa o plano gratuito do serviço web. O banco é provisionado
separadamente. A aplicação executa as migrações na inicialização do contêiner.
