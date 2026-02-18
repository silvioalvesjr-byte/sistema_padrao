"""
Aplicacao base Servcredi para novos projetos internos.

Guia rapido para novos desenvolvedores:
- Este arquivo contem dois blocos de responsabilidade:
  1) Integracao institucional obrigatoria (seguranca, identidade e navegacao).
  2) Fluxo funcional da aplicacao derivada (aqui, consulta por CPF).
- O bloco institucional NAO e opcional. Alteracoes sem autorizacao formal
  podem quebrar o contrato de seguranca e ferir a norma de desenvolvimento
  seguro da Servcredi.
- A evolucao de negocio deve ocorrer no bloco de fluxo funcional, preservando
  interfaces, validacoes e contratos de entrada definidos institucionalmente.
"""

import os
import re

import requests
import urllib3
from dotenv import load_dotenv
from flask import Flask, abort, redirect, render_template, request
from urllib3.exceptions import InsecureRequestWarning

from classes.servcredi_cipher import ServCrediCipher

load_dotenv("./.env")
urllib3.disable_warnings(InsecureRequestWarning)

app = Flask(__name__, template_folder="templates", static_folder="static")

# ============================================================================
# BLOCO 1 - INTEGRACAO OBRIGATORIA SERVCREDI (NAO TRATAR COMO "PILOTO")
# ============================================================================
# Este bloco garante contexto institucional usado pelo header compartilhado.
# Alteracoes aqui podem impactar autenticacao de contexto e navegacao padrao.
# Alteracoes nao autorizadas neste trecho podem comprometer seguranca aplicacional
# e violar a norma de desenvolvimento seguro da Servcredi.
#
# Regra para DEV/IA:
# - Pode refatorar para organizacao interna.
# - Nao pode remover exigencia de Token/Signature sem alinhamento institucional.
# - Nao pode remover envio de `servcredi_system_name` e `servcredi_user` ao template.
# ============================================================================
REDIRECT_HOME_URL = "https://geral.servcredi.com.br/"
SERVCREDI_SYSTEM_NAME = "Sistema Padrão"


# ============================================================================
# BLOCO 2 - SISTEMA PILOTO (EDITAVEL)
# ============================================================================
# Area de modelo para demonstrar:
# - formulario simples (CPF)
# - chamada de API SQL - Essa chamada é padronizada e deve ser usada para todas as consultas.
# - exibicao de retorno em tabela
# ============================================================================
SQL_SERVER = "SCRDB"
SQL_DATABASE = "TI"
SQL_PROCEDURE = "vinculo_perm"


def executar_query_sql(servidor: str, banco_dados: str, nome_procedure: str, parametro0: str):
    """
    Executa uma procedure na API SQL padrao da organizacao.

    Parametros:
    - servidor: nome do servidor SQL (ex.: SCRDB)
    - banco_dados: nome do banco (ex.: TI)
    - nome_procedure: nome da procedure SEM prefixo `proc_sys_`
    - parametro0: valor enviado no primeiro parametro da procedure

    Regras fixas desta funcao (para manter simples e padronizado):
    - URL da API fixa
    - timeout fixo
    - chave Authorization lida do getenv (SQL_AUTH)

    Boas praticas aplicadas:
    - Funcao isolada para integracao externa, facilitando manutencao e testes.
    - Retorno padronizado (status, descricao, tabela) para desacoplar frontend
      do formato completo da resposta da API.
    """
    sql_url = "https://apisistemas.scrweb.servcredi.lan:443/Sql/SqlQuery"
    sql_timeout = 30
    sql_auth = (os.getenv("SQL_AUTH") or "").strip()
    if not sql_auth:
        return "Erro", "SQL_AUTH nao configurada no .env.", []

    payload = {
        "servidor": servidor,
        "banco_dados": banco_dados,
        "nome_procedure": nome_procedure,
        "parametro0": parametro0,
    }

    try:
        resposta_http = requests.post(
            sql_url,
            json=payload,
            timeout=sql_timeout,
            verify=False,
            headers={
                "Authorization": sql_auth,
                "Content-Type": "application/json",
            },
        )
        resposta_http.raise_for_status()
        resposta_json = resposta_http.json()
    except requests.exceptions.RequestException:
        return "Erro", "Falha na comunicacao com a API SQL.", []
    except ValueError:
        return "Erro", "Resposta da API SQL em formato invalido.", []

    resposta = resposta_json.get("Resposta", {})
    status_lista = resposta.get("Status_resposta") or []
    status_item = status_lista[0] if status_lista else {}

    status = status_item.get("status", "Erro")
    desc_status = status_item.get("desc_status", "")
    tabela = resposta.get("Table") if isinstance(resposta.get("Table"), list) else []

    return status, desc_status, tabela


def _validar_contexto_obrigatorio() -> str:
    """
    Valida parametros obrigatorios de acesso institucional.
    Retorna `id_oper` valido. Em caso de falha, aborta ou redireciona.

    Ponto critico de seguranca:
    - Signature e Token compoem o contrato oficial de entrada.
    - Nao reduzir exigencias de validacao neste metodo sem aprovacao formal.
    """
    signature = (request.args.get("Signature") or "").strip()
    token = (request.args.get("Token") or "").strip()

    # Signature e Token fazem parte do contrato de entrada institucional.
    # Nao remover estas validacoes: sao controles minimos de seguranca do fluxo.
    if not signature or not token:
        abort(401)

    cipher = ServCrediCipher()
    id_oper = cipher.decodificar_id_oper(token, ttl_seconds=60)
    if id_oper == "inválido":
        return redirect(REDIRECT_HOME_URL, code=302)

    return id_oper


def _render_template_piloto(cpf, erro, status, desc_status, resultados, id_oper):
    """
    Renderizacao oficial da pagina.

    ATENCAO:
    - O contexto obrigatorio do header fica centralizado aqui.
    - DEV/IA devem operar no bloco piloto (dados do formulario), nao no contexto institucional.
    - Nao retirar variaveis institucionais deste render: isso quebra identidade
      e rastreabilidade de usuario no ecossistema Servcredi.
    """
    return render_template(
        "sistema_padrao.html",
        # ---------------------- DADOS DO SISTEMA PILOTO (EDITAVEL) ----------------------
        cpf=cpf,
        erro=erro,
        status=status,
        desc_status=desc_status,
        resultados=resultados,
        # -------------- DADOS OBRIGATORIOS DA INTEGRACAO INSTITUCIONAL NAO EDITAVEIS -----------------
        servcredi_system_name=SERVCREDI_SYSTEM_NAME,
        servcredi_user=id_oper,
    )


def _processar_formulario_piloto():
    """
    Fluxo do sistema piloto (editavel):
    - valida CPF
    - chama API SQL

    Diretriz de engenharia:
    - Mantenha este fluxo orientado a regras de negocio da aplicacao derivada.
    - Evite acoplar aqui regras institucionais de autenticacao/contexto.
    """
    cpf = ""
    erro = ""
    status = ""
    desc_status = ""
    resultados = []

    if request.method == "POST":
        cpf = re.sub(r"\D", "", (request.form.get("cpf") or ""))
        if not re.fullmatch(r"\d{11}", cpf):
            erro = "Informe um CPF numerico com 11 digitos."
        else:
            status, desc_status, resultados = executar_query_sql(
                servidor=SQL_SERVER,
                banco_dados=SQL_DATABASE,
                nome_procedure=SQL_PROCEDURE,
                parametro0=cpf,
            )

    return cpf, erro, status, desc_status, resultados


@app.route("/", defaults={"path": ""}, methods=["GET", "POST"])
@app.route("/<path:path>", methods=["GET", "POST"])
def catch_all(path):
    # BLOCO OBRIGATORIO (header institucional / contexto de usuario)
    # Este trecho e parte do baseline de seguranca e governanca visual da Servcredi.
    id_oper = _validar_contexto_obrigatorio()
    if not isinstance(id_oper, str):
        # Retorno de redirecionamento quando token invalido.
        return id_oper

    # BLOCO PILOTO (logica de consulta do modelo)
    cpf, erro, status, desc_status, resultados = _processar_formulario_piloto()

    # Aqui a rota envia somente os dados do piloto.
    # O contexto institucional obrigatorio do header e injetado dentro da funcao oficial de renderizacao.
    return _render_template_piloto(
        cpf=cpf,
        erro=erro,
        status=status,
        desc_status=desc_status,
        resultados=resultados,
        id_oper=id_oper,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80, debug=True)
