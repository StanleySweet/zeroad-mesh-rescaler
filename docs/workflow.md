# Workflow

This is the documented workflow for scaling a mesh and all of its animations together.

## When To Use It

Use this when a model is already rigged and animated, and you need a uniformly smaller or larger version without re-authoring the animations manually.

This was used for the ecosystem mod to create scaled fauna variants.

## Inputs You Need

- the art root that contains the `.dae` files
- the skeletal mesh `.dae`
- every animation `.dae` that belongs to the same skeleton
- the uniform scale factor

## Step 1: Build A Manifest

Create a plain text file with one relative `.dae` path per line.

Example:

```text
meshes/ecosystem_babies/skeletal/deer_mesh.dae
animation/ecosystem_babies/quadraped/deer_attack_01.dae
animation/ecosystem_babies/quadraped/deer_death_01.dae
animation/ecosystem_babies/quadraped/deer_death_02.dae
animation/ecosystem_babies/quadraped/deer_idle_01.dae
animation/ecosystem_babies/quadraped/deer_idle_02.dae
animation/ecosystem_babies/quadraped/deer_idle_03.dae
animation/ecosystem_babies/quadraped/deer_idle_04.dae
animation/ecosystem_babies/quadraped/deer_run_01.dae
animation/ecosystem_babies/quadraped/deer_walk_01.dae
animation/ecosystem_babies/quadraped/deer_walk_02.dae
```

The order is not technically important, but keeping the mesh first makes the file easier to audit.

## Step 2: Run The Pure-Python Scaler

```bash
python3 src/zeroad_mesh_rescaler/cli.py \
  --root /absolute/path/to/mod/art \
  --manifest /absolute/path/to/manifest.txt \
  --uniform-scale 0.5
```

Examples:

- `0.5` halves the size
- `2.0` doubles the size

## Step 3: Verify In Blender Or In-Game

After the batch rewrite:

- inspect the mesh
- inspect a few animations
- verify the actor still loads in 0 A.D.
- verify gameplay-side values still make sense for the new visual scale

## What The Tool Actually Changes

- mesh position sources
- bind-pose matrices
- animation output matrices
- translate nodes
- matrix translation terms where the matrix itself is not already scaled

## What It Does Not Change

- actor XML references
- template footprints and obstruction sizes
- selection boxes
- gameplay stats
- skeleton XML

## Practical Advice

- Keep the original files under version control before rescaling.
- Scale the whole mesh + animation family in one batch. Mixing scaled and unscaled files for the same rig is error-prone.
- Prefer one manifest per asset family.
