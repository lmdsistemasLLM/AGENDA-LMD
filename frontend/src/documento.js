// CPF, CNPJ numerico e CNPJ alfanumerico (Receita Federal, julho/2026).
// O License Control guarda e envia o documento sem pontuacao e em MAIUSCULAS no campo `cnpj`.

export function normalizarDocumento(valor) {
  if (valor === null || valor === undefined) return ''
  return String(valor).replace(/[^0-9A-Za-z]/g, '').toUpperCase()
}

function cpfValido(cpf) {
  if (!/^\d{11}$/.test(cpf) || /^(\d)\1{10}$/.test(cpf)) return false
  for (const tamanho of [9, 10]) {
    let soma = 0
    for (let i = 0; i < tamanho; i += 1) soma += Number(cpf[i]) * (tamanho + 1 - i)
    const digito = ((soma * 10) % 11) % 10
    if (digito !== Number(cpf[tamanho])) return false
  }
  return true
}

function digitoCnpj(base) {
  let soma = 0
  let peso = 2
  for (let i = base.length - 1; i >= 0; i -= 1) {
    soma += (base.charCodeAt(i) - 48) * peso
    peso = peso === 9 ? 2 : peso + 1
  }
  const resto = soma % 11
  return resto < 2 ? 0 : 11 - resto
}

function cnpjValido(cnpj) {
  if (!/^[0-9A-Z]{12}[0-9]{2}$/.test(cnpj) || /^(.)\1{13}$/.test(cnpj)) return false
  return digitoCnpj(cnpj.slice(0, 12)) === Number(cnpj[12])
    && digitoCnpj(cnpj.slice(0, 13)) === Number(cnpj[13])
}

export function documentoValido(valor) {
  const documento = normalizarDocumento(valor)
  if (documento.length === 11) return cpfValido(documento)
  if (documento.length === 14) return cnpjValido(documento)
  return false
}

export function tipoDocumento(valor) {
  return normalizarDocumento(valor).length === 11 ? 'cpf' : 'cnpj'
}

// Mascara enquanto o usuario digita: ate 11 numeros 000.000.000-00;
// acima disso ou com letra XX.XXX.XXX/XXXX-00 (no maximo 18 caracteres).
export function mascararDocumento(valor) {
  const documento = normalizarDocumento(valor).slice(0, 14)
  const ehCpf = documento.length <= 11 && /^\d*$/.test(documento)
  const separadores = ehCpf
    ? [[3, '.'], [6, '.'], [9, '-']]
    : [[2, '.'], [5, '.'], [8, '/'], [12, '-']]

  let resultado = ''
  for (let i = 0; i < documento.length; i += 1) {
    const separador = separadores.find(([posicao]) => posicao === i)
    if (separador) resultado += separador[1]
    resultado += documento[i]
  }
  return resultado
}

export function rotuloDocumento(valor) {
  const documento = normalizarDocumento(valor)
  if (documento.length === 11 && /^\d+$/.test(documento)) return 'CPF'
  if (documento.length === 14) return 'CNPJ'
  return 'CPF/CNPJ'
}
