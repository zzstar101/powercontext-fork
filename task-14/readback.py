"""Run supplemental public Task 14 fixtures from the PowerContext checkout."""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import tempfile
from pathlib import Path

from powercontext.builtin.persistence.sqlite import SQLiteConfig
from powercontext.builtin.runtime import (
    BuiltinConfig,
    CaptureSource,
    InferenceConfig,
    RuntimeConfig,
)
from powercontext.builtin.runtime.composition import open_builtin_runtime
from powercontext.builtin.scope import ScopeDraft
from powercontext.server.configuration import server_settings_context

WINDOWS = {
    "en": (
        "My workstation has Python 3.10 installed.",
        "The Beacon project requires Python >=3.12 for production workers on Debian.",
        ("Beacon", "Python >=3.12", "production", "Debian"),
    ),
    "zh": (
        "这台工作站安装了 Python 3.10。",
        "灯塔项目的生产环境在 Debian 上要求 Python >=3.12。",
        ("灯塔", "Python >=3.12", "生产", "Debian"),
    ),
}


class Outcomes(logging.Handler):
    def __init__(self):
        super().__init__()
        self.outcomes = []

    def emit(self, record):
        if getattr(record, "event", None) == "atomic_memory.one_pass":
            self.outcomes.append(record.outcome)


def windows(suite):
    if suite in ("mixed", "all"):
        for layout in ("same", "separate"):
            for lang, (local, policy, required) in WINDOWS.items():
                if layout == "same":
                    sources = [
                        ("notes", (" " if lang == "en" else "").join([local, policy]))
                    ]
                else:
                    sources = [("env", local), ("notes", policy)]
                yield (
                    f"{lang}-{layout}",
                    sources,
                    "notes",
                    required,
                    ("3.10", "工作站", "workstation"),
                )
    if suite in ("resume", "all"):
        manifest = Path(
            "evaluation/memory/atomic_extraction/cases/coding-selection-v1.json"
        )
        for case in json.loads(manifest.read_text(encoding="utf-8"))["cases"]:
            key = case["case_id"]
            if key not in ("en-resume", "zh-resume", "en-run"):
                continue
            expected = case["expected"]
            terms = expected["required_subjects"] + expected["required_literals"]
            sources = [(key, case["evidence"][0]["content"])]
            yield (
                key,
                sources,
                key if terms else None,
                terms,
                expected["forbidden_output_fragments"],
            )


async def evaluate(inference: InferenceConfig, mode: str, window):
    name, sources, cite, required, excluded = window
    tracker = Outcomes()
    logger = logging.getLogger("powercontext.builtin.runtime.atomic_memory_processing")
    old_level = logger.level
    logger.addHandler(tracker)
    logger.setLevel(logging.INFO)
    try:
        with tempfile.TemporaryDirectory() as directory:
            config = BuiltinConfig(
                database=SQLiteConfig(
                    url=f"sqlite+aiosqlite:///{Path(directory) / 'case.db'}"
                ),
                inference=inference,
                runtime=RuntimeConfig(
                    atomic_memory_processing_mode=mode, atomic_memory_related_mode="fts"
                ),
            )
            async with open_builtin_runtime(config) as runtime:
                scope = await runtime.scopes.create(
                    ScopeDraft(
                        title="Services",
                        summary="Deployments",
                        idempotency_key="service",
                    )
                )
                for key, statement in sources:
                    capture = CaptureSource(
                        source_id=key, content=statement, metadata={}
                    )
                    await runtime.sources.for_scope(scope.scope_id).capture(capture)
                batch = await runtime.atomic_memory.for_scope(scope.scope_id).flush(
                    limit=len(sources)
                )
                if not batch.processed:
                    raise RuntimeError("Incomplete flush")
            async with open_builtin_runtime(config) as reopened:
                rows = (
                    await reopened.atomic_memory.for_scope(scope.scope_id).list()
                ).items
    finally:
        logger.removeHandler(tracker)
        logger.setLevel(old_level)

    correct = len(rows) == int(cite is not None)
    if cite and len(rows) == 1:
        record = rows[0].artifact
        correct &= {source.source_id for source in record.lineage.sources} == {cite}
        correct &= all(term in record.content.text for term in required)
        fields = (record.content.text, record.content.description or "")
        correct &= not any(
            term.casefold() in field.casefold() for field in fields for term in excluded
        )
        if name.endswith("-resume"):
            correct &= record.content.kind == "working_note"
    if mode == "one_pass":
        correct &= tracker.outcomes == ["success"]
    print(
        name, mode, "stored", len(rows), "passed" if correct else "failed", flush=True
    )
    return correct


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider_env", type=Path)
    parser.add_argument("--suite", choices=("mixed", "resume", "all"), default="all")
    parser.add_argument(
        "--mode", choices=("one_pass", "per_candidate", "both"), default="both"
    )
    args = parser.parse_args()
    modes = ("per_candidate", "one_pass") if args.mode == "both" else (args.mode,)
    passed = True
    with server_settings_context(env_file=args.provider_env) as settings:
        for mode in modes:
            for window in windows(args.suite):
                try:
                    passed &= await evaluate(settings.inference, mode, window)
                except Exception as error:
                    print(window[0], mode, "error", type(error).__name__, flush=True)
                    passed = False
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
