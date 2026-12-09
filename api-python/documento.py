"""CPF, CNPJ numerico e CNPJ alfanumerico (Receita Federal, julho/2026).

O License Control guarda e envia o documento sem pontuacao e em MAIUSCULAS,
sempre no campo ``cnpj``. Este modulo concentra a normalizacao, a validacao e a
formatacao usadas pelo Agenda.
"""

import re
from typing import Any

_NAO_ALFANUMERICO = re.compile(r"[^0-9A-Za-z]+")
_CNPJ_FORMATO = re.compile(r"^[0-9A-Z]{12}[0-9]{2}$")


def normalizar_documento(valor: Any) -> str:
    """Remove tudo que nao for letra ou numero e converte para maiusculas."""
    if valor is None:
        return ""
    return _NAO_ALFANUMERICO.sub("", str(valor)).upper()


def _cpf_valido(cpf: str) -> bool:
    if not re.fullmatch(r"\d{11}", cpf) or len(set(cpf)) == 1:
        return False
    for tamanho in (9, 10):
        soma = sum(int(cpf[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = (soma * 10) % 11 % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


def _digito_cnpj(base: str) -> int:
    soma = 0
    peso = 2
    for caractere in reversed(base):
        soma += (ord(caractere) - 48) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def _cnpj_valido(cnpj: str) -> bool:
    if not _CNPJ_FORMATO.fullmatch(cnpj) or len(set(cnpj)) == 1:
        return False
    return _digito_cnpj(cnpj[:12]) == int(cnpj[12]) and _digito_cnpj(cnpj[:13]) == int(cnpj[13])


def documento_valido(valor: Any) -> bool:
    """CPF (11 digitos) ou CNPJ numerico/alfanumerico (14 caracteres) com digitos conferidos."""
    documento = normalizar_documento(valor)
    if len(documento) == 11:
        return _cpf_valido(documento)
    if len(documento) == 14:
        return _cnpj_valido(documento)
    return False


def tipo_documento(valor: Any) -> str:
    """'cpf' para 11 caracteres, senao 'cnpj' (padrao, como era antes)."""
    return "cpf" if len(normalizar_documento(valor)) == 11 else "cnpj"


def formatar_documento(valor: Any) -> str:
    """000.000.000-00 para CPF, XX.XXX.XXX/XXXX-00 para CNPJ; outro tamanho volta sem mascara."""
    documento = normalizar_documento(valor)
    if len(documento) == 11:
        return f"{documento[:3]}.{documento[3:6]}.{documento[6:9]}-{documento[9:]}"
    if len(documento) == 14:
        return f"{documento[:2]}.{documento[2:5]}.{documento[5:8]}/{documento[8:12]}-{documento[12:]}"
    return documento


def normalizar_documento_licenca(valor: Any) -> str | None:
    """Documento como o License Control espera, sem quebrar configuracoes antigas.

    Antes o Agenda completava o CNPJ com zeros a esquerda ate 14 digitos (``zfill``),
    o que cobria um ``.env`` com o zero inicial perdido. Isso continua valendo para
    qualquer tamanho numerico diferente de 11; com 11 digitos so quando nao e um CPF
    valido mas vira um CNPJ valido com os zeros. Um CPF segue com 11 digitos.
    """
    documento = normalizar_documento(valor)
    if not documento:
        return None
    if documento.isdigit() and len(documento) < 14:
        completo = documento.zfill(14)
        if len(documento) != 11:
            return completo
        if not _cpf_valido(documento) and _cnpj_valido(completo):
            return completo
    return documento
