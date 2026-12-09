import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  documentoValido,
  mascararDocumento,
  normalizarDocumento,
  rotuloDocumento,
  tipoDocumento,
} from './documento.js'

test('normaliza removendo pontuacao e convertendo para maiusculas', () => {
  assert.equal(normalizarDocumento('12.abc.345/01de-35'), '12ABC34501DE35')
  assert.equal(normalizarDocumento('529.982.247-25'), '52998224725')
  assert.equal(normalizarDocumento(null), '')
})

test('CPF valido e invalido', () => {
  assert.equal(documentoValido('529.982.247-25'), true)
  assert.equal(documentoValido('529.982.247-24'), false)
  assert.equal(documentoValido('111.111.111-11'), false)
})

test('CNPJ numerico (cliente antigo continua valido)', () => {
  assert.equal(documentoValido('11.222.333/0001-81'), true)
  assert.equal(documentoValido('11222333000181'), true)
  assert.equal(documentoValido('11.222.333/0001-82'), false)
  assert.equal(documentoValido('00000000000000'), false)
})

test('CNPJ alfanumerico, inclusive minusculo', () => {
  assert.equal(documentoValido('12.ABC.345/01DE-35'), true)
  assert.equal(documentoValido('12.abc.345/01de-35'), true)
  assert.equal(documentoValido('12.ABC.345/01DE-36'), false)
})

test('mascara automatica enquanto digita', () => {
  assert.equal(mascararDocumento('529'), '529')
  assert.equal(mascararDocumento('5299822'), '529.982.2')
  assert.equal(mascararDocumento('52998224725'), '529.982.247-25')
  assert.equal(mascararDocumento('112223330001810'), '11.222.333/0001-81')
  assert.equal(mascararDocumento('11222333000181'), '11.222.333/0001-81')
  assert.equal(mascararDocumento('12abc'), '12.ABC')
  assert.equal(mascararDocumento('12abc34501de35'), '12.ABC.345/01DE-35')
  assert.equal(mascararDocumento('12.ABC.345/01DE-35').length, 18)
})

test('rotulo e tipo conforme o tamanho', () => {
  assert.equal(rotuloDocumento(''), 'CPF/CNPJ')
  assert.equal(rotuloDocumento('529.982.247-25'), 'CPF')
  assert.equal(rotuloDocumento('11.222.333/0001-81'), 'CNPJ')
  assert.equal(tipoDocumento('529.982.247-25'), 'cpf')
  assert.equal(tipoDocumento('12.ABC.345/01DE-35'), 'cnpj')
})
