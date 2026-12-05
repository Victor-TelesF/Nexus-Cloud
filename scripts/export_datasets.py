#!/usr/bin/env python
"""Exporta os CSVs de reports/datasets a partir das consultas de sql/analysis.

Uso, a partir da raiz do projeto:
    uv run --env-file .env python -m scripts.export_datasets
    uv run --env-file .env python -m scripts.export_datasets --check

Sem argumentos, regenera os CSVs e o manifesto. Com --check, nada é gravado: o resultado atual
de cada consulta é comparado com os CSVs versionados e o código de saída é 1 se houver divergência.

O manifesto (reports/datasets/manifest.json) registra a data-base do banco (nexus.data_base()) e,
para cada consulta, o hash do SQL sem comentários e o hash e o número de linhas de cada CSV.
A exportação se recusa a sobrescrever CSVs quando a data-base do banco difere da registrada no
manifesto; use --update-reference somente ao adotar uma nova data-base de propósito.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import psycopg

from seeds.seed import LoadError, connection_settings


ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / 'sql' / 'analysis'
DATASET_DIR = ROOT / 'reports' / 'datasets'
MANIFEST_PATH = DATASET_DIR / 'manifest.json'

# Por padrão, sql/analysis/<domínio>/<nome>.sql gera reports/datasets/<domínio>/<nome>.csv.
# Arquivos com mais de um SELECT geram um CSV por resultado, na ordem em que aparecem no arquivo.
MULTI_OUTPUT = {
    'financial_risk/late_payment_behavior': (
        'late_payment_count', 'late_payment_detail', 'mean_late_payment_days'),
    'operational_economics/monthly_contracted_revenue_and_estimated_cost': (
        'contract_cost_exploration_2026', 'monthly_contracted_revenue_and_estimated_cost'),
    'revenue_analytics/top_customers_by_cash_receipts': (
        'top_customer_revenue_shares', 'top_customer_revenue_amounts_and_shares'),
    'revenue_analytics/top_five_customer_revenue_concentration': (
        'top_five_customer_revenue_concentration', 'top_five_customer_revenue_shares'),
}


class ExportError(Exception):
    pass


@dataclass(frozen=True)
class Query:
    key: str
    path: Path
    domain: str
    outputs: tuple[str, ...]

    def csv_path(self, name):
        return DATASET_DIR / self.domain / f'{name}.csv'

    def csv_key(self, name):
        return f'{self.domain}/{name}.csv'


def discover_queries(sql_dir=SQL_DIR):
    queries = []
    for path in sorted(sql_dir.glob('*/*.sql')):
        key = f'{path.parent.name}/{path.stem}'
        queries.append(Query(key, path, path.parent.name, MULTI_OUTPUT.get(key, (path.stem,))))
    unknown = set(MULTI_OUTPUT) - {q.key for q in queries}
    if unknown:
        raise ExportError(f'MULTI_OUTPUT referencia consultas inexistentes: {", ".join(sorted(unknown))}.')
    return queries


def normalize_sql(text):
    """Remove comentários de linha e espaços repetidos; ajustes de documentação não alteram o hash."""
    return ' '.join(re.sub(r'--[^\n]*', '', text).split())


def sha256(value):
    return hashlib.sha256(value).hexdigest()


def cell(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return 't' if value else 'f'
    return str(value)


def render_csv(header, rows):
    """CSV com CRLF, o mesmo formato dos arquivos já versionados; NULL vira campo vazio."""
    buffer = io.StringIO(newline='')
    writer = csv.writer(buffer)
    writer.writerow(header)
    writer.writerows([cell(value) for value in row] for row in rows)
    return buffer.getvalue().encode('utf-8')


def run_query(conn, query):
    """Executa o arquivo SQL e devolve, para cada resultado, (conteúdo CSV, quantidade de linhas)."""
    results = []
    with conn.cursor() as cursor:
        cursor.execute(query.path.read_text(encoding='utf-8'), prepare=False)
        while True:
            if cursor.description is not None:
                rows = cursor.fetchall()
                results.append((render_csv([c.name for c in cursor.description], rows), len(rows)))
            if not cursor.nextset():
                break
    if len(results) != len(query.outputs):
        raise ExportError(f'{query.key}: {len(results)} resultados, mas {len(query.outputs)} CSVs previstos '
                          f'(ajuste MULTI_OUTPUT).')
    return results


def read_data_base(conn):
    try:
        return conn.execute('SELECT nexus.data_base()').fetchone()[0].isoformat()
    except psycopg.errors.UndefinedFunction:
        conn.rollback()
        raise ExportError('O banco não possui nexus.data_base(). Ele foi carregado antes dessa função existir; '
                          'recrie o banco (docker compose down -v && docker compose up -d && '
                          'docker compose wait seed).') from None


def load_manifest():
    if not MANIFEST_PATH.exists():
        return None
    return json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))


def build_manifest(data_base, queries, results):
    return {
        'data_base': data_base,
        'queries': {
            q.key: {
                'sql': q.path.relative_to(ROOT).as_posix(),
                'sql_sha256': sha256(normalize_sql(q.path.read_text(encoding='utf-8')).encode('utf-8')),
                'outputs': {q.csv_key(name): {'rows': rows, 'sha256': sha256(content)}
                            for name, (content, rows) in zip(q.outputs, results[q.key])},
            } for q in queries},
    }


def write_manifest(manifest):
    text = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    MANIFEST_PATH.write_text(text, encoding='utf-8')


def orphans(queries):
    expected = {q.csv_path(name) for q in queries for name in q.outputs}
    return sorted(p for p in DATASET_DIR.glob('*/*.csv') if p not in expected)


def collect(conn, queries):
    return {q.key: run_query(conn, q) for q in queries}


def export(conn, queries, update_reference):
    data_base = read_data_base(conn)
    manifest = load_manifest()
    if manifest and manifest['data_base'] != data_base and not update_reference:
        raise ExportError(
            f'O banco tem data-base {data_base}, mas os CSVs foram gerados com {manifest["data_base"]}. '
            f'Nada foi gravado. Recrie o banco com a data-base do manifesto, ou use --update-reference '
            f'para adotar {data_base} e regenerar todos os CSVs.')
    results = collect(conn, queries)
    written = 0
    for q in queries:
        for name, (content, _) in zip(q.outputs, results[q.key]):
            path = q.csv_path(name)
            if path.exists() and path.read_bytes() == content:
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            written += 1
            print(f'gravado: {path.relative_to(ROOT).as_posix()}')
    write_manifest(build_manifest(data_base, queries, results))
    total = sum(len(q.outputs) for q in queries)
    print(f'{total} CSVs verificados, {written} gravados; data-base {data_base}.')
    for path in orphans(queries):
        print(f'aviso: {path.relative_to(ROOT).as_posix()} não é gerado por nenhuma consulta.')
    return 0


def check(conn, queries):
    problems = []
    data_base = read_data_base(conn)
    manifest = load_manifest()
    if manifest is None:
        problems.append(f'{MANIFEST_PATH.relative_to(ROOT).as_posix()} não existe; rode a exportação.')
    elif manifest['data_base'] != data_base:
        problems.append(f'data-base do banco ({data_base}) difere da dos CSVs ({manifest["data_base"]}); '
                        f'recrie o banco com a data-base do manifesto.')
        return report(problems)
    results = collect(conn, queries)
    for q in queries:
        recorded = manifest['queries'].get(q.key) if manifest else None
        if manifest is None:
            pass  # já informado acima; os demais testes ainda comparam os CSVs com o banco
        elif recorded is None:
            problems.append(f'{q.key}: consulta ausente do manifesto.')
        elif recorded['sql_sha256'] != sha256(normalize_sql(q.path.read_text(encoding='utf-8')).encode('utf-8')):
            problems.append(f'{q.key}: o SQL mudou desde a última exportação; regenere os CSVs.')
        for name, (content, rows) in zip(q.outputs, results[q.key]):
            path = q.csv_path(name)
            label = q.csv_key(name)
            if not path.exists():
                problems.append(f'{label}: CSV ausente.')
            elif path.read_bytes() != content:
                current = path.read_bytes().count(b'\n') - 1
                problems.append(f'{label}: difere do resultado atual da consulta ({current} linhas no CSV, {rows} na consulta).')
            elif recorded and recorded['outputs'].get(label, {}).get('sha256') != sha256(content):
                problems.append(f'{label}: manifesto desatualizado.')
    for path in orphans(queries):
        problems.append(f'{path.relative_to(ROOT).as_posix()}: CSV não é gerado por nenhuma consulta.')
    return report(problems)


def report(problems):
    if not problems:
        print('CSVs consistentes com o banco e com as consultas.')
        return 0
    for problem in problems:
        print(f'divergência: {problem}', file=sys.stderr)
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='Compara sem gravar; código de saída 1 se divergir.')
    parser.add_argument('--update-reference', action='store_true',
                        help='Permite regenerar os CSVs quando a data-base do banco difere do manifesto.')
    args = parser.parse_args(argv)
    try:
        queries = discover_queries()
        with psycopg.connect(**connection_settings(), connect_timeout=10) as conn:
            conn.read_only = True
            return check(conn, queries) if args.check else export(conn, queries, args.update_reference)
    except (ExportError, LoadError) as exc:
        print(f'Exportação interrompida: {exc}', file=sys.stderr)
        return 1
    except (psycopg.Error, OSError) as exc:
        print(f'Exportação interrompida: {type(exc).__name__}: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
