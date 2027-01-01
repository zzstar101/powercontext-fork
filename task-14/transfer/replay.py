"""Supplementary SQLite evaluation with the installed PowerContext runtime and synthetic windows."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import logging
import re
import tempfile
from pathlib import Path

import powercontext
from powercontext.builtin.artifacts.atomic_memory.one_pass import one_pass_instructions
from powercontext.builtin.artifacts.memory import MemoryExtractionProfile
from powercontext.builtin.artifacts.prompt.builtin import builtin_prompt_definitions
from powercontext.builtin.persistence.sqlite import SQLiteConfig
from powercontext.builtin.runtime import BuiltinConfig, CaptureSource, RuntimeConfig
from powercontext.builtin.runtime.composition import open_builtin_runtime
from powercontext.builtin.scope import ScopeDraft
from powercontext.server.configuration import server_settings_context


class OutcomeTracker(logging.Handler):
    def __init__(self):
        super().__init__()
        self.outcomes = []

    def emit(self, record):
        if getattr(record, "event", None) == "atomic_memory.one_pass":
            self.outcomes.append(record.outcome)


def identities():
    definitions = builtin_prompt_definitions(MemoryExtractionProfile.CODING)
    definition = next(item for item in definitions if item.key == "atomic_memory.extract")
    prompt = definition.resolve("transfer", None)
    body = prompt.compiled_instructions
    options = {}
    if prompt.selected_version.endswith(".v5"):
        options["extraction_version"] = prompt.selected_version
    strings = {"extraction": body, "one_pass": one_pass_instructions(body, **options)}
    return {key: hashlib.sha256(value.encode()).hexdigest() for key, value in strings.items()}


def validate(path):
    items = json.loads(path.read_text(encoding="utf-8"))
    assert len({item["id"] for item in items}) == len(items) == 8
    for item in items:
        assert re.fullmatch("[a-z0-9_-]+", item["id"])
        assert len(item["sources"]) in (1, 2)
        lines = {s["id"]: s["text"] for s in item["sources"]}
        assert len(lines) == len(item["sources"]) and item["policy_source"] in lines
        assert item["must"] and all(word in lines[item["policy_source"]] for word in item["must"])
        assert item["exclude"] and all(
            any(word.casefold() in v.casefold() for v in lines.values()) for word in item["exclude"]
        )
    return items


async def evaluate(settings, tracker, mode, item):
    tracker.outcomes.clear()
    with tempfile.TemporaryDirectory() as directory:
        config = BuiltinConfig(
            database=SQLiteConfig(url=f"sqlite+aiosqlite:///{Path(directory) / 'test.db'}"),
            inference=settings.inference,
            runtime=RuntimeConfig(atomic_memory_processing_mode=mode, atomic_memory_related_mode="fts"),
        )
        async with open_builtin_runtime(config) as runtime:
            scope = await runtime.scopes.create(
                ScopeDraft(title="Development", summary="Project notes", idempotency_key="dev")
            )
            for source in item["sources"]:
                await runtime.sources.for_scope(scope.scope_id).capture(
                    CaptureSource(source_id=source["id"], content=source["text"], metadata={})
                )
            batch = await runtime.atomic_memory.for_scope(scope.scope_id).flush(limit=len(item["sources"]))
            assert batch.processed and batch.current_cursor == len(item["sources"])
        async with open_builtin_runtime(config) as runtime:
            rows = (await runtime.atomic_memory.for_scope(scope.scope_id).list()).items
        facts = [
            {
                "kind": row.artifact.content.kind,
                "text": row.artifact.content.text,
                "description": row.artifact.content.description or "",
                "sources": [source.source_id for source in row.artifact.lineage.sources],
            }
            for row in rows
        ]
    if mode == "one_pass" and tracker.outcomes != ["success"]:
        raise RuntimeError("one_pass did not finish directly")
    expected = {item["policy_source"]}
    correct = any(
        set(fact["sources"]) == expected and all(term in fact["text"] for term in item["must"]) for fact in facts
    )
    unwanted = any(
        set(fact["sources"]) - expected
        or any(
            marker.casefold() in fact[field].casefold()
            for marker in item["exclude"]
            for field in ("text", "description")
        )
        for fact in facts
    )
    result = dict(
        count=len(facts), retained=correct, excluded_seen=unwanted, strict=len(facts) == 1 and correct and not unwanted
    )
    return result, facts


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("env", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--cases", type=Path, default=Path(__file__).with_name("cases.json"))
    parser.add_argument("--private", action="store_true")
    args = parser.parse_args()
    assert Path(powercontext.__file__).resolve().is_relative_to(Path.cwd() / "src")
    data = validate(args.cases)
    args.out.mkdir(exist_ok=False, parents=True)
    identity = dict(cases_sha256=hashlib.sha256(args.cases.read_bytes()).hexdigest(), **identities())
    (args.out / "identity.json").write_text(json.dumps(identity, indent=2) + "\n")
    logger = logging.getLogger("powercontext.builtin.runtime.atomic_memory_processing")
    tracker = OutcomeTracker()
    previous = logger.level
    logger.addHandler(tracker)
    logger.setLevel(logging.INFO)
    try:
        with server_settings_context(env_file=args.env) as settings:
            for mode in ("one_pass", "per_candidate"):
                for item in data:
                    summary = {"mode": mode, "id": item["id"]}
                    try:
                        metrics, facts = await evaluate(settings, tracker, mode, item)
                        summary.update(metrics)
                        if args.private:
                            dst = args.out / (mode + "-" + item["id"] + ".private.json")
                            dst.write_text(json.dumps(facts, ensure_ascii=False) + "\n")
                    except Exception as exc:
                        summary["error"] = type(exc).__name__
                    with (args.out / "counts.jsonl").open("a") as stream:
                        stream.write(json.dumps(summary) + "\n")
                    print(json.dumps(summary), flush=True)
    finally:
        logger.removeHandler(tracker)
        logger.setLevel(previous)


if __name__ == "__main__":
    asyncio.run(main())
