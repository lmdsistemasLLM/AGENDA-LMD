import os
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

_APPDATA = tempfile.mkdtemp(prefix="agenda-lmd-test-")
os.environ["APPDATA"] = _APPDATA
os.environ.setdefault("JWT_SECRET", "segredo-de-teste-com-tamanho-suficiente-123456")
os.environ.setdefault("LICENSE_API_URL", "https://license.example.test/api")

# firebird_support usa APIs do Windows (ctypes.WinDLL); para testar so a parte de
# licenca, troca os modulos de Firebird por versoes vazias quando nao for Windows.
if os.name != "nt":
    sys.modules.setdefault("firebird_support", types.SimpleNamespace(
        DEFAULT_CHARSET="AUTO",
        DEFAULT_PORT=3050,
        current_settings=lambda: {},
        diagnostics_snapshot=lambda: {},
    ))
    sys.modules.setdefault("firebird_configuration", types.SimpleNamespace(
        apply_runtime_overrides=lambda payload: None,
        save_runtime_selection=lambda payload: None,
    ))

import license_service  # noqa: E402
import settings_service  # noqa: E402


def _remote_activation(payload):
    return {
        "token": "remote-token",
        "license": {"id": "lic-1", "status": "active", "expiresAt": "2099-12-31T00:00:00+00:00"},
        "project": {"slug": payload["projectSlug"]},
    }


class LicencaComDocumentoTest(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(_APPDATA, ignore_errors=True)
        os.makedirs(_APPDATA, exist_ok=True)
        self.enviados = []

        def fake_post(path_suffix, data):
            self.enviados.append((path_suffix, data))
            return _remote_activation(data)

        patches = [
            mock.patch.object(license_service, "_post_license_api", side_effect=fake_post),
            mock.patch.object(license_service, "_get_remote_license_status", return_value={"status": "active"}),
        ]
        for patcher in patches:
            patcher.start()
            self.addCleanup(patcher.stop)

    def _ativar(self, documento):
        return license_service.activate_license({
            "cnpj": documento,
            "licenseKey": "CHAVE-1",
            "projectSlug": license_service.PROJECT_SLUG,
        })

    def test_cpf_com_pontuacao_e_enviado_com_11_digitos_no_campo_cnpj(self):
        resposta = self._ativar("529.982.247-25")
        self.assertEqual(self.enviados[0][1]["cnpj"], "52998224725")
        self.assertEqual(resposta["cnpj"], "52998224725")

    def test_cnpj_alfanumerico_minusculo_e_enviado_em_maiusculas(self):
        resposta = self._ativar("12.abc.345/01de-35")
        self.assertEqual(self.enviados[0][1]["cnpj"], "12ABC34501DE35")
        self.assertEqual(resposta["cnpj"], "12ABC34501DE35")

    def test_cliente_antigo_com_cnpj_continua_igual(self):
        resposta = self._ativar("11.222.333/0001-81")
        self.assertEqual(self.enviados[0][1]["cnpj"], "11222333000181")
        self.assertEqual(resposta["status"], "active")
        # Cache antigo (CNPJ sem zero a esquerda) continua sendo reconhecido offline.
        cache = license_service.load_license_cache()
        self.assertEqual(cache["cnpj"], "11222333000181")

    def test_cache_offline_compara_documento_normalizado(self):
        self._ativar("529.982.247-25")
        restaurado = license_service._restore_cached_license({
            "cnpj": "52998224725",
            "licenseKey": "CHAVE-1",
            "projectSlug": license_service.PROJECT_SLUG,
        })
        self.assertIsNotNone(restaurado)

        self._ativar("12.ABC.345/01DE-35")
        restaurado = license_service._restore_cached_license({
            "cnpj": "12abc34501de35",
            "licenseKey": "CHAVE-1",
            "projectSlug": license_service.PROJECT_SLUG,
        })
        self.assertIsNotNone(restaurado)

    def test_verify_token_envia_documento_normalizado(self):
        self._ativar("529.982.247-25")
        license_service._verify_remote_license_token("tok", "529.982.247-25", "slug")
        self.assertEqual(self.enviados[-1], ("licenses/verify-token", {
            "token": "tok",
            "cnpj": "52998224725",
            "projectSlug": "slug",
        }))


class ConfiguracaoLicenseCnpjTest(unittest.TestCase):
    def _salvar(self, documento, atual=""):
        payload = {"license": {"licenseKey": "K", "cnpj": documento, "projectSlug": "agenda-lmd-preview"}}
        return settings_service._build_license_env_updates(payload, {"LICENSE_CNPJ": atual})

    def test_aceita_cpf_e_grava_sem_pontuacao(self):
        self.assertEqual(self._salvar("529.982.247-25")["LICENSE_CNPJ"], "52998224725")

    def test_aceita_cnpj_alfanumerico(self):
        self.assertEqual(self._salvar("12.abc.345/01de-35")["LICENSE_CNPJ"], "12ABC34501DE35")

    def test_recusa_documento_digitado_invalido(self):
        with self.assertRaises(settings_service.SettingsValidationError):
            self._salvar("12.ABC.345/01DE-36")
        with self.assertRaises(settings_service.SettingsValidationError):
            self._salvar("529.982.247-24")

    def test_nao_recusa_valor_ja_gravado(self):
        # Valor antigo do .env com digito que nao confere: mantem como esta.
        self.assertEqual(self._salvar("11.222.333/0001-82", atual="11222333000182")["LICENSE_CNPJ"], "11222333000182")

    def test_tipo_documento_na_leitura(self):
        payload = settings_service._license_settings_payload({"LICENSE_CNPJ": "52998224725", "LICENSE_KEY": "K"})
        self.assertEqual(payload["tipoDocumento"], "cpf")
        payload = settings_service._license_settings_payload({"LICENSE_CNPJ": "11222333000181", "LICENSE_KEY": "K"})
        self.assertEqual(payload["tipoDocumento"], "cnpj")


if __name__ == "__main__":
    unittest.main()
