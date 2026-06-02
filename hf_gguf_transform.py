#!/usr/bin/env python3
import argparse
import os
from pathlib import Path

import requests

from x8Dquanta import GGUF_MAGIC, save_gguf


def collect_files_from_directory(directory, max_size=None):
    files = {}
    root_path = Path(directory)

    for path in sorted(root_path.rglob("*")):
        if not path.is_file():
            continue

        relative_path = path.relative_to(root_path)
        if any(part.startswith(".") for part in relative_path.parts):
            continue

        file_size = path.stat().st_size
        if max_size is not None and file_size > max_size:
            continue

        rel_path = str(path.relative_to(root_path))
        files[rel_path] = path.read_bytes()

    return files


def convert_path_to_gguf(source_path, output_path, metadata=None, max_file_size=None):
    source_path = Path(source_path)
    if source_path.is_file():
        files = {source_path.name: source_path.read_bytes()}
    elif source_path.is_dir():
        files = collect_files_from_directory(source_path, max_size=max_file_size)
    else:
        raise ValueError(f"Source path does not exist: {source_path}")

    if not files:
        raise ValueError(f"No files found in {source_path} to convert")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    save_gguf(files, str(output_path))
    return str(output_path)


def convert_directory_to_gguf(source_dir, output_path, metadata=None, max_file_size=None):
    return convert_path_to_gguf(source_dir, output_path, metadata=metadata, max_file_size=max_file_size)


def download_model_and_convert(repo_id, revision, token, cache_dir, output_path, max_file_size=None):
    try:
        from huggingface_hub import HfApi, hf_hub_url
    except ImportError as exc:
        raise ImportError(
            "huggingface_hub is required for HF model download. Install it with `pip install huggingface-hub`."
        ) from exc

    api = HfApi()
    model_info = api.model_info(repo_id, revision=revision, repo_type="model")
    file_entries = [s for s in model_info.siblings if not s.rfilename.startswith('.')]

    if not file_entries:
        raise ValueError(f"No downloadable files found for Hugging Face repo: {repo_id}")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    headers = {}
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"

    with open(output_path, "wb") as out_file:
        out_file.write(GGUF_MAGIC)
        for file_info in file_entries:
            if max_file_size is not None and file_info.size is not None and file_info.size > max_file_size:
                continue

            file_url = hf_hub_url(repo_id, filename=file_info.rfilename, revision=revision, repo_type="model")
            response = requests.get(file_url, headers=headers, stream=True)
            response.raise_for_status()

            for chunk in response.iter_content(chunk_size=131072):
                if chunk:
                    out_file.write(chunk)

    return str(output_path)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert a local model directory/file or a Hugging Face model to x8D sub-byte GGUF format."
    )
    parser.add_argument("source", help="Local input path or HF repo id")
    parser.add_argument("--output", default=None, help="Output .gguf filename")
    parser.add_argument("--revision", default=None, help="Model revision or branch (for HF repo)")
    parser.add_argument("--cache-dir", default=None, help="Hugging Face cache directory")
    parser.add_argument("--token", default=os.environ.get("HUGGINGFACE_TOKEN"), help="Hugging Face token or env HUGGINGFACE_TOKEN")
    parser.add_argument("--max-file-size", type=int, default=None, help="Skip source files larger than this size in bytes")
    parser.add_argument("--local", action="store_true", help="Treat source as a local path and do not download from Hugging Face")
    return parser.parse_args()


def main():
    args = parse_args()
    output = args.output or f"{Path(args.source).name}.gguf"

    if args.local or Path(args.source).exists():
        print(f"Converting local path {args.source} to {output}...")
        output_path = convert_path_to_gguf(
            args.source,
            output,
            max_file_size=args.max_file_size,
        )
    else:
        print(f"Downloading model {args.source} and converting to {output}...")
        output_path = download_model_and_convert(
            args.source,
            args.revision,
            args.token,
            args.cache_dir,
            output,
            max_file_size=args.max_file_size,
        )

    print(f"Saved sub-byte gguf container to {output_path}")


if __name__ == "__main__":
    main()
