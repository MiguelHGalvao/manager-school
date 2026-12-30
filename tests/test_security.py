"""Validação do protótipo com banco temporário e dados exclusivamente fictícios."""
import importlib
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

import pandas as pd
from openpyxl import load_workbook

from security import configuracao_valida, destino_local, texto_planilha


class TestSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.user = "teste-ficticio"
        cls.password = "senha-ficticia-apenas-teste-2027"
        cls.secret = "chave-ficticia-exclusiva-do-teste-" + "x"*32
        cls.env = patch.dict(os.environ, {
            "APP_USERNAME": cls.user, "APP_PASSWORD": cls.password,
            "SECRET_KEY": cls.secret, "COOKIE_SECURE": "0",
            "DATABASE_PATH": str(Path(cls.temp.name) / "escola-teste.db"),
        })
        cls.env.start()
        cls.addClassCleanup(cls.env.stop)
        cls.mod = importlib.import_module("app")
        cls.mod.app.config["TESTING"] = True

    def setUp(self):
        self.client = self.mod.app.test_client()

    def csrf(self):
        self.client.get("/login")
        with self.client.session_transaction() as s:
            return s["_csrf_token"]

    def login(self, password=None, next_path="/"):
        return self.client.post("/login", data={
            "usuario": self.user, "senha": password or self.password,
            "proximo": next_path, "csrf_token": self.csrf(),
        })

    def test_configuracao(self):
        self.assertFalse(configuracao_valida("", "", ""))
        self.assertFalse(configuracao_valida("user", "troque-por-uma-senha-forte", self.secret))
        self.assertFalse(configuracao_valida("user", self.password, "troque-por-uma-chave-longa-e-aleatoria"))
        self.assertTrue(configuracao_valida(self.user, self.password, self.secret))

    def test_bloqueio_sem_configuracao(self):
        with patch.object(self.mod, "SENHA_APP", ""):
            with patch.object(self.mod, "listar_alunos") as dados:
                self.assertEqual(self.client.get("/").status_code, 503)
                self.assertEqual(self.client.get("/login").status_code, 503)
                self.assertEqual(self.client.get("/healthz").status_code, 503)
                dados.assert_not_called()
        self.assertEqual(self.client.get("/healthz").status_code, 200)

    def test_rotas_privadas_e_exportacao(self):
        for path in ["/", "/alunos/1", "/relatorios", "/relatorios/csv", "/relatorios/excel", "/relatorios/pdf"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/login", response.location)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(self.client.post("/notas").status_code, 302)

    def test_login_e_logout(self):
        resposta = self.login()
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(resposta.location, "/")
        principal = self.client.get("/")
        self.assertEqual(principal.status_code, 200)
        self.assertEqual(principal.headers["Cache-Control"], "no-store")
        self.assertEqual(principal.headers["X-Frame-Options"], "DENY")
        with self.client.session_transaction() as s:
            csrf = s["_csrf_token"]
        self.assertEqual(self.client.post("/logout", data={"csrf_token": csrf}).status_code, 302)
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_csrf_e_senha_errada(self):
        self.assertEqual(self.client.post("/login", data={"senha": self.password}).status_code, 400)
        self.assertEqual(self.login(password="senha-errada").status_code, 200)
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_sessao_expirada_ou_rotacionada(self):
        self.login()
        with patch.object(self.mod, "SENHA_APP", "outra-senha-ficticia-2027"):
            self.assertEqual(self.client.get("/").status_code, 302)
        self.login()
        with self.client.session_transaction() as s:
            s["auth_started"] = time.time() - 1900
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_destino_externo(self):
        for valor in ("https://example.invalid", "//example.invalid", "/%5cexample.invalid", "/%2fexample.invalid"):
            self.assertEqual(destino_local(valor), "/")
        self.assertEqual(destino_local("/relatorios"), "/relatorios")
        self.assertEqual(self.login(next_path="//example.invalid").location, "/")

    def test_exportacao_formula(self):
        self.login()
        self.assertEqual(texto_planilha("=1+1"), "'=1+1")
        self.assertEqual(texto_planilha(-1), -1)
        df = pd.DataFrame([{"aluno_id":1,"aluno":"=1+1","turma_id":1,"turma":"Turma fictícia",
                            "ano":2027,"disciplina":"Disciplina fictícia","bimestre":1,"nota":8.0}])
        with patch.object(self.mod, "filtrar_relatorio", return_value=df):
            csv = self.client.get("/relatorios/csv")
            self.assertEqual(csv.status_code, 200)
            self.assertIn("'=1+1", csv.data.decode("utf-8-sig"))
            xlsx = self.client.get("/relatorios/excel")
            self.assertEqual(xlsx.status_code, 200)
            livro = load_workbook(BytesIO(xlsx.data))
            try:
                self.assertEqual(livro["Notas"]["B2"].value, "=1+1")
                self.assertEqual(livro["Notas"]["B2"].data_type, "s")
            finally:
                livro.close()


if __name__ == "__main__":
    unittest.main()
