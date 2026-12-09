import unittest

from documento import (
    documento_valido,
    formatar_documento,
    normalizar_documento,
    normalizar_documento_licenca,
    tipo_documento,
)


class NormalizarDocumentoTest(unittest.TestCase):
    def test_remove_pontuacao_e_converte_para_maiusculas(self):
        self.assertEqual(normalizar_documento("12.abc.345/01de-35"), "12ABC34501DE35")
        self.assertEqual(normalizar_documento("529.982.247-25"), "52998224725")
        self.assertEqual(normalizar_documento(" 11.222.333/0001-81 "), "11222333000181")
        self.assertEqual(normalizar_documento(None), "")


class DocumentoValidoTest(unittest.TestCase):
    def test_cpf_valido(self):
        self.assertTrue(documento_valido("529.982.247-25"))
        self.assertTrue(documento_valido("52998224725"))

    def test_cpf_invalido(self):
        self.assertFalse(documento_valido("529.982.247-24"))
        self.assertFalse(documento_valido("111.111.111-11"))

    def test_cnpj_numerico(self):
        self.assertTrue(documento_valido("11.222.333/0001-81"))
        self.assertFalse(documento_valido("11.222.333/0001-82"))
        self.assertFalse(documento_valido("00000000000000"))

    def test_cnpj_alfanumerico(self):
        self.assertTrue(documento_valido("12.ABC.345/01DE-35"))
        self.assertTrue(documento_valido("12.abc.345/01de-35"))
        self.assertFalse(documento_valido("12.ABC.345/01DE-36"))

    def test_tamanhos_errados(self):
        self.assertFalse(documento_valido(""))
        self.assertFalse(documento_valido("1234567890"))
        self.assertFalse(documento_valido("12ABC34501DE3A"))


class FormatarDocumentoTest(unittest.TestCase):
    def test_mascaras(self):
        self.assertEqual(formatar_documento("52998224725"), "529.982.247-25")
        self.assertEqual(formatar_documento("11222333000181"), "11.222.333/0001-81")
        self.assertEqual(formatar_documento("12abc34501de35"), "12.ABC.345/01DE-35")

    def test_tipo(self):
        self.assertEqual(tipo_documento("529.982.247-25"), "cpf")
        self.assertEqual(tipo_documento("11.222.333/0001-81"), "cnpj")
        self.assertEqual(tipo_documento("12.ABC.345/01DE-35"), "cnpj")


class NormalizarDocumentoLicencaTest(unittest.TestCase):
    def test_cpf_nao_vira_cnpj(self):
        self.assertEqual(normalizar_documento_licenca("529.982.247-25"), "52998224725")

    def test_cnpj_alfanumerico_mantem_letras(self):
        self.assertEqual(normalizar_documento_licenca("12.abc.345/01de-35"), "12ABC34501DE35")

    def test_cnpj_antigo_com_zero_perdido_continua_completado(self):
        # Comportamento anterior (zfill) preservado para CNPJ que comeca com zero.
        self.assertEqual(normalizar_documento_licenca("4252011000110"), "04252011000110")
        self.assertEqual(normalizar_documento_licenca("11.222.333/0001-81"), "11222333000181")
        # 11 digitos que nao sao CPF valido mas sao CNPJ valido com os zeros.
        self.assertEqual(normalizar_documento_licenca("12345000165"), "00012345000165")

    def test_vazio(self):
        self.assertIsNone(normalizar_documento_licenca(""))
        self.assertIsNone(normalizar_documento_licenca(None))


if __name__ == "__main__":
    unittest.main()
