"""Política de acesso do protótipo local/privado. Não é autenticação multiusuário."""
from __future__ import annotations

import hashlib
import hmac
import time
from urllib.parse import unquote, urlsplit

SESSION_SECONDS = 1800


def configuracao_valida(usuario: str, senha: str, chave: str) -> bool:
    return (
        bool(usuario.strip()) and 12 <= len(senha) <= 256 and bool(senha.strip())
        and len(chave) >= 32 and bool(chave.strip())
        and not senha.lower().startswith("troque-")
        and not chave.lower().startswith("troque-")
        and senha != usuario and chave != senha
    )


def igual(valor: str, esperado: str) -> bool:
    return hmac.compare_digest(valor.encode("utf-8"), esperado.encode("utf-8"))


def marcador(usuario: str, senha: str, chave: str) -> str:
    # Marcador de sessão assinado com a chave privada; não armazena senha no cookie.
    return hmac.new(chave.encode("utf-8"), (usuario+"\0"+senha).encode("utf-8"),
                    hashlib.sha256).hexdigest()


def sessao_valida(estado, usuario: str, senha: str, chave: str) -> bool:
    token = estado.get("auth_tag")
    inicio = estado.get("auth_started")
    if not configuracao_valida(usuario, senha, chave):
        return False
    return (isinstance(token, str) and isinstance(inicio, (int, float))
            and 0 <= time.time() - inicio <= SESSION_SECONDS
            and igual(token, marcador(usuario, senha, chave)))


def destino_local(valor: str, padrao: str = "/") -> str:
    decodificado = unquote(valor or "")
    if not decodificado.startswith("/") or decodificado.startswith("//"):
        return padrao
    if "\\" in decodificado or any(ord(c) < 32 or ord(c) == 127 for c in decodificado):
        return padrao
    partes = urlsplit(decodificado)
    if partes.scheme or partes.netloc:
        return padrao
    return valor


def texto_planilha(valor):
    """Mitigação para textos não confiáveis em exportação CSV."""
    if isinstance(valor, str):
        limpo = valor.lstrip()
        if valor.startswith(("\t", "\r", "\n")) or limpo.startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")):
            return "'" + valor
    return valor
