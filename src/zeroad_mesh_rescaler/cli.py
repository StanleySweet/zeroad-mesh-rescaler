#!/usr/bin/env python3

from __future__ import annotations

import argparse
import math
import xml.etree.ElementTree as et
from pathlib import Path

COLLADA_NS_URI = "http://www.collada.org/2005/11/COLLADASchema"
COLLADA_NS = {"c": COLLADA_NS_URI}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Scale COLLADA meshes and animations in place without Blender. "
            "This is the standalone extractor of the ecosystem mod scaling logic."
        )
    )
    parser.add_argument(
        "--root",
        required=True,
        type=Path,
        help="Root directory used to resolve relative manifest paths.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Optional text file with one relative .dae path per line.",
    )
    parser.add_argument(
        "--uniform-scale",
        type=float,
        required=True,
        help="Uniform scale multiplier to bake into matching COLLADA data.",
    )
    return parser.parse_args()


def iter_dae_files(root: Path, manifest: Path | None) -> list[Path]:
    if manifest is None:
        return sorted(root.rglob("*.dae"))

    dae_files: list[Path] = []
    for raw_line in manifest.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        dae_files.append(root / line)
    return dae_files


def validate_inputs(root: Path, dae_files: list[Path], manifest: Path | None) -> None:
    if not root.is_dir():
        raise SystemExit(f"--root does not exist or is not a directory: {root}")
    if manifest is not None and not manifest.is_file():
        raise SystemExit(f"--manifest does not exist: {manifest}")

    missing = [path for path in dae_files if not path.is_file()]
    if missing:
        missing_text = "\n".join(str(path) for path in missing)
        raise SystemExit(f"Some manifest paths do not exist:\n{missing_text}")


def scale_matrix_translation(values: list[float], index: int, scale_factor: float) -> None:
    values[index + 3] *= scale_factor
    values[index + 7] *= scale_factor
    values[index + 11] *= scale_factor


def apply_uniform_scale_to_dae(path: Path, scale_factor: float) -> bool:
    if abs(scale_factor - 1.0) < 1e-9 or not path.exists():
        return False

    try:
        tree = et.parse(path)
    except et.ParseError:
        return False

    root = tree.getroot()
    changed = False

    for source in root.findall(".//c:source", COLLADA_NS):
        float_array = source.find("./c:float_array", COLLADA_NS)
        accessor = source.find("./c:technique_common/c:accessor", COLLADA_NS)
        if float_array is None or accessor is None or not float_array.text:
            continue

        stride = int(accessor.get("stride", "1"))
        params = [param.get("name") for param in accessor.findall("./c:param", COLLADA_NS)]
        source_id = (source.get("id") or "").lower()
        values = [float(value) for value in float_array.text.split()]

        if (
            stride >= 3
            and params[:3] == ["X", "Y", "Z"]
            and "position" in source_id
            and len(values) % stride == 0
        ):
            for index in range(0, len(values), stride):
                values[index] *= scale_factor
                values[index + 1] *= scale_factor
                values[index + 2] *= scale_factor
            float_array.text = " ".join(f"{value:.9g}" for value in values)
            changed = True
            continue

        if stride == 16 and "bind" in source_id and "pose" in source_id and len(values) % 16 == 0:
            for index in range(0, len(values), 16):
                scale_matrix_translation(values, index, scale_factor)
            float_array.text = " ".join(f"{value:.9g}" for value in values)
            changed = True
            continue

        if stride == 16 and "output" in source_id and len(values) % 16 == 0:
            for index in range(0, len(values), 16):
                scale_matrix_translation(values, index, scale_factor)
            float_array.text = " ".join(f"{value:.9g}" for value in values)
            changed = True

    for translate in root.findall(".//c:translate", COLLADA_NS):
        if not translate.text:
            continue
        values = [float(value) for value in translate.text.split()]
        if len(values) != 3:
            continue
        translate.text = " ".join(f"{value * scale_factor:.9g}" for value in values)
        changed = True

    for matrix in root.findall(".//c:matrix", COLLADA_NS):
        if not matrix.text:
            continue
        values = [float(value) for value in matrix.text.split()]
        if len(values) != 16:
            continue

        col0 = math.sqrt(values[0] ** 2 + values[4] ** 2 + values[8] ** 2)
        col1 = math.sqrt(values[1] ** 2 + values[5] ** 2 + values[9] ** 2)
        col2 = math.sqrt(values[2] ** 2 + values[6] ** 2 + values[10] ** 2)
        if any(abs(value - 1.0) > 1e-4 for value in (col0, col1, col2)):
            continue

        values[3] *= scale_factor
        values[7] *= scale_factor
        values[11] *= scale_factor
        matrix.text = " ".join(f"{value:.9g}" for value in values)
        changed = True

    if changed:
        tree.write(path, encoding="utf-8", xml_declaration=True)
    return changed


def main() -> int:
    args = parse_args()
    dae_files = iter_dae_files(args.root, args.manifest)
    validate_inputs(args.root, dae_files, args.manifest)

    for dae_file in dae_files:
        changed = apply_uniform_scale_to_dae(dae_file, args.uniform_scale)
        status = "scaled" if changed else "skipped"
        print(f"{status}: {dae_file}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
