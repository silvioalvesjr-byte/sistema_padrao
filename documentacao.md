# Documentacao do Sistema Padrao Servcredi

## Objetivo
Este projeto e o baseline oficial para novos sistemas internos da Servcredi.
Ele entrega uma estrutura minima e obrigatoria com:

- integracao institucional (contexto de usuario e navegacao padrao);
- menu superior/header corporativo compartilhado;
- fluxo exemplo de formulario + consulta via API SQL + exibicao em tabela.

Use este repositório como ponto de partida para sua nova aplicacao, preservando
os contratos obrigatorios e evoluindo apenas o bloco funcional do seu sistema.

## Aviso de seguranca e conformidade (obrigatorio)
Alguns trechos sao mandatórios por norma de desenvolvimento seguro da Servcredi.

- Nao remover validacoes de `Signature` e `Token` em `sistema_padrao.py`.
- Nao alterar sem autorizacao o include do header em `templates/sistema_padrao.html`.
- Nao modificar a estrutura institucional de `templates/_servcredi_header.html`.
- Nao remover do `render_template` os campos `servcredi_system_name` e `servcredi_user`.
- Nunca insira ou armazene segredos sensíveis (como arquivos `.env`, tokens de acesso ou chaves criptográficas) em controle de versão (git ou similares). Esses dados devem ser mantidos apenas em ambientes seguros, específicos de cada ambiente (desenvolvimento, homologação, produção) e nunca compartilhados no repositório do código.

Alteracoes nao autorizadas nesses pontos podem comprometer seguranca, rastreabilidade
e padronizacao institucional.

## Arquitetura do baseline
Separacao de responsabilidades:

- `sistema_padrao.py`
  - inicializa a aplicacao Flask;
  - valida contexto institucional obrigatorio;
  - processa o fluxo funcional (CPF -> consulta SQL -> retorno para template).
- `classes/servcredi_cipher.py`
  - decodifica token institucional com Fernet;
  - encapsula regra de validade/expiracao de token.
- `templates/_servcredi_header.html`
  - componente institucional compartilhado (somente leitura para projetos derivados).
- `templates/sistema_padrao.html`
  - pagina do sistema derivado (zona editavel para formulario e resultado).
- `static/sistema_padrao.css`
  - estilos base, incluindo classes `servcredi_*` do header institucional.

## Como executar localmente
### Opcao 1: Python local
1. Configure o ambiente Python e dependencias.
2. Crie o arquivo `.env` na raiz do projeto.
3. Instale as dependencias:

   `pip install -r requirements.txt`

4. Execute:

   `python3 sistema_padrao.py`

5. A aplicacao iniciara em:

   `http://0.0.0.0:80`

### Opcao 2: Docker
1. Crie o arquivo `.env` a partir do exemplo:

   `cp .env.example .env`

2. Preencha no `.env` os valores reais de `SQL_AUTH` e `SERVCREDI_CIPHER_KEY`.
3. Suba o projeto com build:

   `docker compose up --build`

4. Para executar em segundo plano:

   `docker compose up -d --build`

5. Para parar os containers:

   `docker compose down`

## Configuracao de ambiente
Variaveis obrigatorias no `.env`:

- `SQL_AUTH`: credencial para autorizacao na API SQL.
- `SERVCREDI_CIPHER_KEY`: chave Fernet para decodificacao de token institucional.

Boas praticas:

- nunca registrar valor dessas variaveis em log;
- nunca commitar `.env`;
- usar segredo por ambiente (dev/hml/prd), sem reuso indevido.

## Git e protecao de segredos
Arquivos adicionados para reduzir risco de vazamento de credenciais e manter o repositorio limpo:

- `.gitignore`
  - ignora `.env` e variacoes (`.env.*`, exceto `.env.example`);
  - ignora chaves/certificados (`*.pem`, `*.key`, `*.crt`, `*.p12`, `*.pfx`);
  - ignora ambientes virtuais e caches Python (`.venv/`, `venv/`, `sistema_padrao_venv/`, `__pycache__/` etc.).
- `.dockerignore`
  - evita enviar para o contexto de build itens sensiveis e desnecessarios;
  - impede que `.env` e ambientes virtuais sejam copiados para a imagem.
- `.env.example`
  - arquivo modelo para onboarding sem expor segredos reais.

Recomendacao operacional:

- use sempre `.env` local/seguro, nunca versionado;
- antes de commit, revise alteracoes para garantir ausencia de credenciais;
- se houver exposicao acidental de segredo, revogue e gere nova credencial imediatamente.

## Containerizacao (arquivos adicionados)
Arquivos criados para iniciar o projeto em container:

- `Dockerfile`
  - imagem base: `python:3.12-slim-bookworm`;
  - copia `requirements.txt`, instala dependencias e copia o codigo;
  - comando padrao: `python sistema_padrao.py`.
- `docker-compose.yml`
  - servico `sistema_padrao`;
  - porta `80:80`;
  - leitura de variaveis via `env_file: .env`;
  - politica de reinicio `unless-stopped`.

Comandos uteis:

- build da imagem: `docker compose build`
- subir servico: `docker compose up`
- logs: `docker compose logs -f`
- parar/remover: `docker compose down`

## Fluxo da requisicao (alto nivel)
1. Requisicao chega com `Signature` e `Token`.
2. Backend valida parametros obrigatorios e decodifica `id_oper`.
3. Usuario envia CPF no formulario.
4. Backend valida CPF (11 digitos numericos).
5. Backend chama API SQL padrao com `servidor`, `banco_dados`, `nome_procedure`, `parametro0`.
6. Backend renderiza status + tabela no template.

## Contratos tecnicos relevantes
- Endpoint SQL fixo: `https://apisistemas.scrweb.servcredi.lan:443/Sql/SqlQuery`
- Estrutura de resposta esperada: `Resposta -> Status_resposta -> Table`
- Parametros de procedure no baseline:
  - `SQL_SERVER = "SCRDB"`
  - `SQL_DATABASE = "TI"`
  - `SQL_PROCEDURE = "vinculo_perm"`

## Boas praticas de engenharia para quem vai derivar este projeto
- manter funcoes pequenas e com responsabilidade unica;
- isolar integracoes externas em funcoes dedicadas;
- padronizar retorno de erro para nao vazar detalhes internos;
- validar entrada o mais cedo possivel (ex.: CPF no backend);
- preservar comentarios obrigatorios para orientar novos devs e IA.

## Guia de continuidade da documentacao (padrao para novos sistemas)
Ao transformar este baseline em outro sistema, mantenha esta estrutura de documento:

1. Objetivo do sistema
2. Aviso de seguranca e conformidade
3. Arquitetura
4. Como executar
5. Configuracao de ambiente
6. Fluxos de negocio
7. Contratos tecnicos
8. Boas praticas
9. Historico de evolucao

### Template de historico de evolucao
- `YYYY-MM-DD - vX.Y.Z - [tipo]`
- Alteracao:
- Motivo:
- Impacto:
- Responsavel:

Isso facilita onboarding, auditoria tecnica e continuidade entre times.
