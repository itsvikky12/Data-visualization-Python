#!/usr/bin/env python3
"""Run lightweight, read-only integrity checks over this learning repository."""

from __future__ import annotations

import ast
import csv
import json
import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile
import xml.etree.ElementTree as ET

from PIL import Image, UnidentifiedImageError

try:
    from IPython.core.inputtransformer2 import TransformerManager
except ImportError as exc:  # IPython is installed through the project requirements.
    raise SystemExit("Install project requirements before running this checker.") from exc


ROOT = Path(__file__).resolve().parents[1]
SKIPPED_DIRECTORIES = {
    ".git",
    ".venv",
    "PythonDataScienceHandbook",
    "__pycache__",
    ".ipynb_checkpoints",
}


def project_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIPPED_DIRECTORIES for part in path.relative_to(ROOT).parts):
            continue
        yield path


def relative(path: Path) -> str:
    return str(path.relative_to(ROOT))


def check_python(path: Path, errors: list[str]) -> None:
    try:
        source = path.read_text(encoding="utf-8")
        if not source.strip():
            errors.append(f"{relative(path)}: Python file is empty")
            return
        ast.parse(source, filename=relative(path))
    except (OSError, SyntaxError, UnicodeError) as exc:
        errors.append(f"{relative(path)}: Python syntax/read error: {exc}")


def check_notebook(
    path: Path,
    transformer: TransformerManager,
    errors: list[str],
    warnings: list[str],
) -> tuple[int, int]:
    try:
        notebook = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        errors.append(f"{relative(path)}: notebook JSON/read error: {exc}")
        return 0, 0

    if not isinstance(notebook, dict):
        errors.append(f"{relative(path)}: notebook root must be a JSON object")
        return 0, 0
    cells = notebook.get("cells")
    if notebook.get("nbformat") != 4 or not isinstance(cells, list):
        errors.append(f"{relative(path)}: expected a Jupyter notebook v4 with a cells list")
        return 0, 0
    if not cells:
        errors.append(f"{relative(path)}: notebook has no cells")
        return 0, 0

    code_cells = 0
    error_outputs = 0
    allowed_types = {"code", "markdown", "raw"}
    for index, cell in enumerate(cells):
        if not isinstance(cell, dict) or cell.get("cell_type") not in allowed_types:
            errors.append(f"{relative(path)} cell {index}: invalid cell type")
            continue

        source = cell.get("source", "")
        if isinstance(source, list) and all(isinstance(line, str) for line in source):
            source = "".join(source)
        if not isinstance(source, str):
            errors.append(f"{relative(path)} cell {index}: source must be text or a list of text")
            continue

        if cell.get("cell_type") != "code":
            continue
        code_cells += 1
        outputs = cell.get("outputs", [])
        has_saved_error = any(
            isinstance(output, dict) and output.get("output_type") == "error"
            for output in outputs
        ) if isinstance(outputs, list) else False
        if has_saved_error:
            error_outputs += 1

        if not source.strip():
            continue
        try:
            # IPython's auto-magic accepts bare ``pip install`` lines as ``%pip``.
            # Make that implicit notebook syntax explicit for static compilation.
            lines = source.splitlines(keepends=True)
            for line_index, line in enumerate(lines):
                stripped = line.lstrip()
                if stripped.startswith("pip install "):
                    indentation = line[: len(line) - len(stripped)]
                    lines[line_index] = indentation + "%" + stripped
                    break
            transformed = transformer.transform_cell("".join(lines))
            compile(transformed, f"{relative(path)} cell {index}", "exec")
        except SyntaxError as exc:
            message = f"{relative(path)} cell {index}: invalid code-cell syntax: {exc.msg}"
            if has_saved_error:
                warnings.append(message + " (saved as an error-example cell)")
            else:
                errors.append(message)
        else:
            if has_saved_error:
                warnings.append(
                    f"{relative(path)} cell {index}: saved error output; confirm it is an intentional lesson"
                )
    return code_cells, error_outputs


def check_csv(path: Path, errors: list[str]) -> int:
    try:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if not header:
                errors.append(f"{relative(path)}: CSV is empty or has no header")
                return 0
            width = len(header)
            row_count = 0
            bad_rows = []
            for row_number, row in enumerate(reader, start=2):
                row_count += 1
                if len(row) != width and len(bad_rows) < 5:
                    bad_rows.append(row_number)
            if bad_rows:
                errors.append(
                    f"{relative(path)}: row width differs from the {width}-column header at rows {bad_rows}"
                )
            return row_count
    except (OSError, UnicodeError, csv.Error) as exc:
        errors.append(f"{relative(path)}: CSV read error: {exc}")
        return 0


def check_pdf(path: Path, errors: list[str]) -> None:
    try:
        with path.open("rb") as handle:
            if not handle.read(5).startswith(b"%PDF-"):
                errors.append(f"{relative(path)}: missing PDF file signature")
    except OSError as exc:
        errors.append(f"{relative(path)}: PDF read error: {exc}")


def check_xlsx(path: Path, errors: list[str]) -> None:
    try:
        with ZipFile(path) as archive:
            bad_member = archive.testzip()
            required = {"[Content_Types].xml", "xl/workbook.xml"}
            missing = required.difference(archive.namelist())
            if bad_member:
                errors.append(f"{relative(path)}: corrupt Excel archive member {bad_member}")
            if missing:
                errors.append(f"{relative(path)}: missing Excel archive entries {sorted(missing)}")
    except (OSError, BadZipFile) as exc:
        errors.append(f"{relative(path)}: Excel archive error: {exc}")


def check_image(path: Path, errors: list[str]) -> None:
    try:
        with Image.open(path) as image:
            image.verify()
    except (OSError, UnidentifiedImageError) as exc:
        errors.append(f"{relative(path)}: image read error: {exc}")


def check_svg(path: Path, errors: list[str]) -> None:
    try:
        ET.parse(path)
    except (OSError, ET.ParseError) as exc:
        errors.append(f"{relative(path)}: SVG/XML read error: {exc}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    counts = {"python": 0, "notebooks": 0, "cells": 0, "csv": 0, "rows": 0, "pdf": 0, "xlsx": 0, "images": 0, "svg": 0}
    transformer = TransformerManager()

    for path in project_files():
        suffix = path.suffix.lower()
        if suffix == ".py":
            counts["python"] += 1
            check_python(path, errors)
        elif suffix == ".ipynb":
            counts["notebooks"] += 1
            code_cells, _ = check_notebook(path, transformer, errors, warnings)
            counts["cells"] += code_cells
        elif suffix == ".csv":
            counts["csv"] += 1
            counts["rows"] += check_csv(path, errors)
        elif suffix == ".pdf":
            counts["pdf"] += 1
            check_pdf(path, errors)
        elif suffix == ".xlsx":
            counts["xlsx"] += 1
            check_xlsx(path, errors)
        elif suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".tif", ".tiff"}:
            counts["images"] += 1
            check_image(path, errors)
        elif suffix == ".svg":
            counts["svg"] += 1
            check_svg(path, errors)

    print(
        "Checked {python} Python files, {notebooks} notebooks ({cells} code cells), "
        "{csv} CSV files ({rows} data rows), {pdf} PDFs, {xlsx} Excel files, "
        "and {images} raster images/{svg} SVGs.".format(**counts)
    )
    for warning in warnings:
        print(f"WARN: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"Project checks found {len(errors)} error(s) and {len(warnings)} warning(s).")
        return 1
    print(f"Project checks passed with {len(warnings)} notebook warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
