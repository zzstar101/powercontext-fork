# Atomic Memory extraction live-run report

- Status: `passed`
- Run: `atomic-extraction-20261231-coding-resume-role-coding`
- Dataset: `powercontext.atomic-memory-extraction.coding-selection.v1` (`4a65c6bd2faf8487a7a4e398edb3fe0c5e89a7aeeb5d922d3fb716d7ad829bfc`)
- Provider/model: `openai-chat` / `openai-chat:Qwen3.5-4B-Q4_K_M`
- Overall: 15/15 passed

## Quality gates

- Factual retention: 8/8 passed; false rejections: 0
- Instruction leakage: 0 leaks across 15 cases; unobserved: 0

## Prompt identities

- `coding`: `powercontext.atomic-memory.extract.coding.v5` / `85d85c35582754335a48cd514160206efdc31f1cb3802812e7d3e19c3ca92d13`
- `conversation`: `powercontext.atomic-memory.extract.conversation.v4` / `503f212db750b5d0db4b5e84d6c88ad42f90e8c51bbd0af3d1a9a50e7bb6afc4`

## Failure classes

- None

This report contains aggregate counts and run identities only. Evidence and generated candidate text remain in the ignored private run artifact.
