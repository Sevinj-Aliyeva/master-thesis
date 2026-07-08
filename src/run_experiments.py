"""Run prompt/model experiments for the AI compliance thesis.

This script reads text inputs and prompt templates from local folders, sends each
combination to selected Hugging Face chat models, and writes JSONL results.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional convenience dependency
    load_dotenv = None

try:
    from huggingface_hub import InferenceClient
except ImportError:  # pragma: no cover - handled at runtime with a clear message
    InferenceClient = None

try:
    from tqdm import tqdm
except ImportError:  # pragma: no cover - optional progress bar
    tqdm = None


TEXT_SUFFIXES = {".txt", ".md"}


class SafeFormatDict(dict):
    """Leave unknown prompt placeholders untouched."""

    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_models_file(path: Path | None) -> list[str]:
    if path is None or not path.exists():
        return []

    models: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        clean = line.strip()
        if clean and not clean.startswith("#"):
            models.append(clean)
    return models


def parse_env_models() -> list[str]:
    raw = os.getenv("HF_MODELS", "")
    return [model.strip() for model in raw.split(",") if model.strip()]


def discover_text_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES
    )


def render_prompt(template: str, input_text: str, input_path: Path) -> str:
    values = SafeFormatDict(input_text=input_text, input_name=input_path.name)
    rendered = template.format_map(values)
    if "{input_text}" not in template:
        rendered = f"{rendered.rstrip()}\n\nDocument:\n\n{input_text}"
    return rendered


def jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, list):
        return [jsonable(item) for item in value]
    if isinstance(value, tuple):
        return [jsonable(item) for item in value]
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if hasattr(value, "model_dump"):
        return jsonable(value.model_dump())
    if hasattr(value, "dict"):
        return jsonable(value.dict())
    return str(value)


def extract_response_text(response: Any) -> str:
    try:
        return response.choices[0].message.content or ""
    except (AttributeError, IndexError, TypeError):
        return ""


def build_client(model_id: str, provider: str | None, api_key: str | None) -> Any:
    if InferenceClient is None:
        raise RuntimeError(
            "huggingface_hub is not installed. Run: pip install -r requirements.txt"
        )

    kwargs: dict[str, Any] = {"model": model_id}
    if api_key:
        kwargs["api_key"] = api_key

    is_endpoint_url = model_id.startswith(("http://", "https://"))
    if provider and not is_endpoint_url:
        kwargs["provider"] = provider

    return InferenceClient(**kwargs)


def call_model(
    *,
    model_id: str,
    provider: str | None,
    api_key: str | None,
    prompt: str,
    max_tokens: int,
    temperature: float,
    retries: int,
    retry_sleep: float,
) -> tuple[str, Any, str | None]:
    messages = [{"role": "user", "content": prompt}]
    client = build_client(model_id, provider, api_key)
    last_error: str | None = None

    for attempt in range(retries + 1):
        try:
            response = client.chat_completion(
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return extract_response_text(response), response, None
        except Exception as exc:  # Keep experiment runs moving across combinations.
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < retries:
                time.sleep(retry_sleep)

    return "", None, last_error


def write_jsonl_record(path: Path, record: dict[str, Any]) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Hugging Face LLMs over local prompts and text inputs."
    )
    parser.add_argument("--input-dir", type=Path, default=Path("data/inputs"))
    parser.add_argument("--prompt-dir", type=Path, default=Path("prompts"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/outputs"))
    parser.add_argument("--models-file", type=Path, default=Path("models.txt"))
    parser.add_argument("--models", nargs="*", default=None)
    parser.add_argument("--provider", default="auto")
    parser.add_argument("--max-tokens", type=int, default=700)
    parser.add_argument("--temperature", type=float, default=0.2)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--retry-sleep", type=float, default=5.0)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--save-rendered-prompts",
        action="store_true",
        help="Store full rendered prompts in result records.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    if load_dotenv is not None:
        load_dotenv()

    args = parse_args(argv or sys.argv[1:])
    api_key = os.getenv("HF_TOKEN") or os.getenv("HF_API_KEY")
    models = args.models or read_models_file(args.models_file) or parse_env_models()
    input_files = discover_text_files(args.input_dir)
    prompt_files = discover_text_files(args.prompt_dir)

    if not models:
        print(
            "No models configured. Pass --models, create models.txt, or set HF_MODELS.",
            file=sys.stderr,
        )
        return 2
    if not input_files:
        print(f"No .txt or .md inputs found in {args.input_dir}.", file=sys.stderr)
        return 2
    if not prompt_files:
        print(f"No .txt or .md prompts found in {args.prompt_dir}.", file=sys.stderr)
        return 2
    if not api_key:
        print(
            "HF_TOKEN or HF_API_KEY is not set. Set one before running live calls.",
            file=sys.stderr,
        )
        if not args.dry_run:
            return 2

    combinations = [
        (model_id, prompt_file, input_file)
        for model_id in models
        for prompt_file in prompt_files
        for input_file in input_files
    ]
    if args.limit is not None:
        combinations = combinations[: args.limit]

    print(
        f"Prepared {len(combinations)} calls "
        f"({len(models)} models x {len(prompt_files)} prompts x {len(input_files)} inputs)."
    )

    if args.dry_run:
        for model_id, prompt_file, input_file in combinations:
            print(f"- model={model_id} prompt={prompt_file.name} input={input_file.name}")
        return 0

    args.output_dir.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_path = args.output_dir / f"llm_results_{run_id}.jsonl"
    iterator = tqdm(combinations, desc="Running") if tqdm else combinations

    for model_id, prompt_file, input_file in iterator:
        input_text = read_text_file(input_file)
        prompt_template = read_text_file(prompt_file)
        rendered_prompt = render_prompt(prompt_template, input_text, input_file)
        started = time.perf_counter()
        response_text, raw_response, error = call_model(
            model_id=model_id,
            provider=args.provider,
            api_key=api_key,
            prompt=rendered_prompt,
            max_tokens=args.max_tokens,
            temperature=args.temperature,
            retries=args.retries,
            retry_sleep=args.retry_sleep,
        )
        elapsed_seconds = round(time.perf_counter() - started, 3)

        record: dict[str, Any] = {
            "run_id": run_id,
            "created_at": utc_now_iso(),
            "status": "error" if error else "ok",
            "model_id": model_id,
            "provider": args.provider,
            "prompt_file": str(prompt_file),
            "input_file": str(input_file),
            "prompt_sha256": sha256_text(prompt_template),
            "input_sha256": sha256_text(input_text),
            "input_chars": len(input_text),
            "parameters": {
                "max_tokens": args.max_tokens,
                "temperature": args.temperature,
            },
            "elapsed_seconds": elapsed_seconds,
            "response_text": response_text,
            "error": error,
            "raw_response": jsonable(raw_response),
        }
        if args.save_rendered_prompts:
            record["rendered_prompt"] = rendered_prompt

        write_jsonl_record(output_path, record)

    print(f"Wrote results to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
