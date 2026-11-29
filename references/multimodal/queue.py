"""Durable media queue and operator reconciliation; no provider data is public."""
import json
import time

from .core import database, digest


def register(cache, key, spec, source, scope):
    identity = digest([scope, spec])
    with database(cache) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS media_queue (
            identity TEXT PRIMARY KEY, request_key TEXT NOT NULL UNIQUE, scope TEXT NOT NULL,
            phase TEXT NOT NULL, model TEXT NOT NULL, source TEXT NOT NULL, spec TEXT NOT NULL,
            created REAL NOT NULL
        )""")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT request_key FROM media_queue WHERE identity=?", (identity,)).fetchone()
        if row:
            return row[0]
        known = db.execute("SELECT 1 FROM requests WHERE key=? AND scope=?", (key, scope)).fetchone()
        unknown = db.execute("""SELECT 1 FROM requests r LEFT JOIN media_queue q ON q.request_key=r.key
            LEFT JOIN request_models m ON m.key=r.key WHERE r.scope=? AND m.key IS NULL AND r.state IN ('submitted','received','complete','reconciled_unprocessed')
            AND instr(r.key, ':')=0 AND q.request_key IS NULL LIMIT 1""", (scope,)).fetchone()
        if unknown and not known:
            raise ValueError("Existem checkpoints legados sem identidade semântica no projeto. Registre o lote original primeiro.")
        db.execute("INSERT INTO media_queue VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   (identity, key, scope, spec["phase"], spec["model"], str(source), json.dumps(spec), time.time()))
        return key


def status(cache):
    with database(cache) as db:
        queue_exists = db.execute("SELECT 1 FROM sqlite_master WHERE name='media_queue'").fetchone()
        if queue_exists:
            jobs = db.execute("""SELECT q.request_key, q.phase, q.model, COALESCE(r.state,'queued')
                FROM media_queue q LEFT JOIN requests r ON q.request_key=r.key ORDER BY q.created""").fetchall()
            jobs = [dict(key=key, phase=phase, model=model, state=state) for key, phase, model, state in jobs]
        else:
            jobs = []
        requests = db.execute("SELECT key, started, state FROM requests ORDER BY started").fetchall()
        circuits = db.execute("SELECT model, failures, open_until FROM circuits ORDER BY model").fetchall()
        return {"jobs": jobs, "circuits": [dict(model=model, failures=failures, open_until=until)
                                            for model, failures, until in circuits], "requests": [dict(key=key, started=started, state=state)
                                           for key, started, state in requests]}


def reconcile(cache, report):
    """Aggregate evidence cannot release individual submissions."""
    evidence = report["evidence"]
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("Indique a origem da reconciliação.")
    kind = report["kind"]
    if kind == "aggregate":
        required = ("input_tokens", "output_tokens", "requests", "http_503")
        if any(type(report.get(x)) is not int or report[x] < 0 for x in required):
            raise ValueError("Informe contadores agregados inteiros não negativos.")
        if report["http_503"] > report["requests"]:
            raise ValueError("Erros excedem o total de solicitações.")
    elif kind == "confirmed_unprocessed":
        if type(report.get("input_tokens")) is not int or report["input_tokens"] < 0:
            raise ValueError("Informe os tokens de entrada medidos para esta solicitação.")
    else:
        raise ValueError("Tipo de reconciliação inválido.")
    with database(cache) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS reconciliation (
            id TEXT PRIMARY KEY, recorded REAL NOT NULL, report TEXT NOT NULL
        )""")
        db.execute("BEGIN IMMEDIATE")
        stored = db.execute("INSERT OR IGNORE INTO reconciliation VALUES (?, ?, ?)",
                            (digest(report), time.time(), json.dumps(report))).rowcount
        if stored and kind == "confirmed_unprocessed":
            changed = db.execute("""UPDATE requests SET state='reconciled_unprocessed', input_tokens=?
                WHERE key=? AND state='submitted'""", (report["input_tokens"], report["key"])).rowcount
            if changed != 1:
                raise ValueError("A tentativa indicada precisa estar em estado submitted.")
    return {"recorded": bool(stored), "kind": kind}
