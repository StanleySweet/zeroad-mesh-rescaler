# zeroad-mesh-rescaler

Batch-rescale a 0 A.D. / Zero A.D. COLLADA mesh together with all animation files that belong to the same skeleton.

This tool was extracted from the workflow used in the ecosystem mod, where fauna baby variants were created by scaling an existing mesh plus its full animation set.

This standalone tool is extracted from the pure-Python COLLADA scaling logic inside `ecosystem_mod/tools/export_fauna_variant.py`.

## What It Does

- scales mesh position sources
- scales bind-pose matrices
- scales animation output matrices
- scales `<translate>` values
- scales matrix translations when the matrix is effectively unscaled and only the translation should change

## Typical Use Case

If you want to shrink or enlarge an animated animal, unit, or prop set:

1. make a manifest listing the mesh and every animation file that uses the same skeleton
2. run Blender in background mode with this script
3. verify the scaled mesh and animations in-game

An ecosystem-mod example manifest is included at [examples/ecosystem-fauna-scale-manifest.txt](examples/ecosystem-fauna-scale-manifest.txt).

## Requirements

- Python 3
- a mesh plus animations already exported as COLLADA `.dae`

## Usage

### Scale files listed in a manifest

```bash
python3 src/zeroad_mesh_rescaler/cli.py \
  --root /path/to/mod/art \
  --manifest examples/ecosystem-fauna-scale-manifest.txt \
  --uniform-scale 0.5
```

### Scale every `.dae` under a root

```bash
python3 src/zeroad_mesh_rescaler/cli.py \
  --root /path/to/mod/art \
  --uniform-scale 1.25
```

## Workflow

See [docs/workflow.md](docs/workflow.md) for the documented "mesh + all animations" workflow used for the ecosystem mod and reusable for other 0 A.D. mods.

## Ruff

This repo is configured for Ruff:

```bash
ruff check .
```

## Notes

- The tool edits files in place.
- It does not update actor XML, template XML, or gameplay values.
- It does not discover related animations automatically; the manifest is the source of truth.
