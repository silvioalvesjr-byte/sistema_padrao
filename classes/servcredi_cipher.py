from cryptography.fernet import Fernet, InvalidToken
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv("../.env")

class ServCrediCipher:
    """
    Componente de criptografia institucional da Servcredi.

    Responsabilidade:
    - Decodificar token de acesso para obter `id_oper` de forma segura.

    Regra obrigatoria:
    - Este componente faz parte do contrato de seguranca da aplicacao base.
      Alteracoes nao autorizadas podem comprometer autenticacao contextual e
      ferir a norma de desenvolvimento seguro da Servcredi.
    """

    def __init__(self, key: Optional[str] = None):
        # A chave deve ser Fernet valida (base64 urlsafe, 32 bytes).
        # Nunca versionar chave no codigo-fonte; usar apenas variavel de ambiente.
        key = key or os.getenv("SERVCREDI_CIPHER_KEY")
        if not key:
            raise RuntimeError("SERVCREDI_CIPHER_KEY não definida")
        self._fernet = Fernet(key.encode("utf-8"))

    def decodificar_id_oper(self, token: str, ttl_seconds: Optional[int] = None) -> str:
        """
        Recebe token e devolve id_oper.
        Se ttl_seconds for informado, expira o token (recomendado).
        Retorna "inválido" se falhar.

        Boas praticas:
        - Falhas criptograficas nao propagam stacktrace para camada web.
        - O chamador recebe resposta controlada ("inválido"), reduzindo vazamento
          de detalhes internos.
        """
        try:
            if not token:
                return "inválido"

            raw = token.encode("utf-8")
            # Mantido com TTL fixo por diretriz institucional atual.
            # Qualquer alteracao de janela de validade deve ser aprovada formalmente.
            #if ttl_seconds is None:
            #    plain = self._fernet.decrypt(raw)
            #else:
            #    plain = self._fernet.decrypt(raw, ttl=ttl_seconds)
            plain = self._fernet.decrypt(raw, ttl=3600)

            return plain.decode("utf-8")

        except InvalidToken:
            return "inválido"

