"""Regressões da exportação dos CSVs.

Os testes de consistência não usam banco. O teste de integração exige um servidor PostgreSQL
descartável via NEXUS_SEED_TEST_DSN (como em test_seed.py): ele cria um banco temporário com a
data-base do manifesto e confirma que os CSVs versionados são exatamente o resultado das consultas.
"""

from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from decimal import Decimal
from io import StringIO
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
import uuid

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

from scripts import export_datasets as export
from seeds import seed


ROOT = Path(__file__).resolve().parents[1]


class RenderTests(unittest.TestCase):
    def test_csv_uses_crlf_empty_nulls_and_exact_numeric_text(self):
        content = export.render_csv(['a', 'b', 'c', 'd'], [(Decimal('46.60'), None, date(2026, 10, 28), True)])
        self.assertEqual(content, b'a,b,c,d\r\n46.60,,2026-10-28,t\r\n')

    def test_csv_quotes_only_when_required(self):
        content = export.render_csv(['Valor Mensal', 'nome'], [(1, 'Silva, Souza "ME"')])
        self.assertEqual(content, b'Valor Mensal,nome\r\n1,"Silva, Souza ""ME"""\r\n')

    def test_normalized_sql_ignores_comments_and_whitespace(self):
        first = '-- título\nSELECT  1 -- fim\n  FROM t;\n'
        second = '--outro título\nSELECT 1 FROM t;'
        self.assertEqual(export.normalize_sql(first), export.normalize_sql(second))
        self.assertNotEqual(export.normalize_sql(first), export.normalize_sql('SELECT 2 FROM t;'))


class ConsistencyTests(unittest.TestCase):
    """Verificam, sem banco, que consultas, CSVs, manifesto e Compose contam a mesma história."""

    @classmethod
    def setUpClass(cls):
        cls.queries = export.discover_queries()
        cls.manifest = export.load_manifest()

    def test_manifest_exists(self):
        self.assertIsNotNone(self.manifest, 'Rode: python -m scripts.export_datasets')

    def test_every_expected_csv_exists_and_is_in_the_manifest(self):
        for query in self.queries:
            recorded = self.manifest['queries'].get(query.key)
            self.assertIsNotNone(recorded, f'{query.key} ausente do manifesto')
            for name in query.outputs:
                self.assertTrue(query.csv_path(name).exists(), query.csv_key(name))
                self.assertIn(query.csv_key(name), recorded['outputs'])

    def test_no_csv_without_a_query(self):
        self.assertEqual(export.orphans(self.queries), [])

    def test_manifest_matches_csv_files_and_sql(self):
        for query in self.queries:
            recorded = self.manifest['queries'][query.key]
            sql_hash = export.sha256(export.normalize_sql(query.path.read_text(encoding='utf-8')).encode('utf-8'))
            self.assertEqual(recorded['sql_sha256'], sql_hash, f'{query.key}: SQL mudou; regenere os CSVs')
            for name in query.outputs:
                self.assertEqual(recorded['outputs'][query.csv_key(name)]['sha256'],
                                 export.sha256(query.csv_path(name).read_bytes()), query.csv_key(name))

    def test_compose_seed_uses_the_manifest_data_base(self):
        compose = (ROOT / 'compose.yaml').read_text(encoding='utf-8')
        found = re.findall(r'"--as-of",\s*"(\d{4}-\d{2}-\d{2})"', compose)
        self.assertEqual(found, [self.manifest['data_base']])

    def test_queries_do_not_depend_on_the_current_date(self):
        for query in self.queries:
            code = export.normalize_sql(query.path.read_text(encoding='utf-8')).lower()
            for forbidden in ('current_date', 'now()', 'current_timestamp', 'localtimestamp'):
                self.assertNotIn(forbidden, code, f'{query.key} usa {forbidden}; use nexus.data_base()')

    def test_export_refuses_a_database_with_another_data_base(self):
        class Result:
            def fetchone(self):
                return (date(2026, 11, 30),)

        class Connection:
            def execute(self, *_):
                return Result()

        with self.assertRaisesRegex(export.ExportError, 'Nada foi gravado'):
            export.export(Connection(), self.queries, update_reference=False)


@unittest.skipUnless(os.environ.get('NEXUS_SEED_TEST_DSN'), 'Exige PostgreSQL descartável via NEXUS_SEED_TEST_DSN')
class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.database = 'nexus_seed_test_' + uuid.uuid4().hex
        self.admin = psycopg.connect(os.environ['NEXUS_SEED_TEST_DSN'], autocommit=True)
        self.admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(self.database)))
        self.dsn = make_conninfo(os.environ['NEXUS_SEED_TEST_DSN'], dbname=self.database)
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.addCleanup(self.drop_database)

    def drop_database(self):
        try:
            self.admin.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(self.database)))
        finally:
            self.admin.close()

    def load(self, as_of):
        with patch.dict(os.environ, {'DATABASE_URL': self.dsn}), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            code = seed.main(['--state-dir', self.directory.name, '--init-schema', '--seed', '42', '--as-of', as_of])
        self.assertEqual(code, 0)

    def run_check(self):
        output, errors = StringIO(), StringIO()
        with patch.dict(os.environ, {'DATABASE_URL': self.dsn}), redirect_stdout(output), redirect_stderr(errors):
            code = export.main(['--check'])
        return code, output.getvalue(), errors.getvalue()

    def test_versioned_csvs_are_reproduced_from_the_reference_data_base(self):
        self.load(export.load_manifest()['data_base'])
        code, _, errors = self.run_check()
        self.assertEqual(code, 0, errors)

    def test_check_reports_a_different_data_base(self):
        self.load('2026-11-30')
        code, _, errors = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn('data-base do banco (2026-11-30)', errors)


if __name__ == '__main__':
    unittest.main()
