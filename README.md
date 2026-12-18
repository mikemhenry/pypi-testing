# OpenFE RBFE validation

[![Validate OpenFE installed via pip](https://github.com/mikemhenry/pypi-testing/actions/workflows/validation.yaml/badge.svg)](https://github.com/mikemhenry/pypi-testing/actions/workflows/validation.yaml)

This repository tests a relative binding free energy (RBFE) workflow with OpenFE and partial charges assigned by OpenFF NAGL.

**Install [`openfe-pypi`](https://pypi.org/project/openfe-pypi/) and use
`import openfe` in Python.** 
The [`openfe` distribution on PyPI](https://pypi.org/project/openfe/) belongs to an unrelated feature engineering project.

## Installation

These Bash examples target Python 3.12 on Linux x86-64. 
They use CPU-only PyTorch for NAGL and CUDA 12 for OpenMM. The [OMSF index](https://pypi.omsf.io/simple/openmmforcefields/) provides the `openmmforcefields` wheel.

Choose **one** installation method. For a quick test, use pip or `uv pip` in a fresh `.venv` at the repository root. 
If uv already manages your project, go straight to [uv projects and workspaces](#uv-projects-and-workspaces).

**For CPU-only runs**, omit `'openmm[cuda12]'` from the quick install commands or remove the `openmm-cuda-12` dependency from the managed example. 

### pip

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch
python -m pip install --extra-index-url https://pypi.omsf.io/simple/ \
    openfe-pypi 'openmm[cuda12]'
python -m pip check
```

Install PyTorch first because [pip compares candidates across all configured indexes](https://pip.pypa.io/en/stable/cli/pip_install/#finding-packages).
Adding the CPU index with `--extra-index-url` alone can still select a CUDA build of PyTorch from PyPI.

### uv pip

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install --index https://pypi.omsf.io/simple/ --torch-backend cpu \
    openfe-pypi 'openmm[cuda12]'
uv pip check
```

[uv selects the PyTorch index](https://docs.astral.sh/uv/guides/integration/pytorch/) with `--torch-backend cpu`. 
OpenMM can still use CUDA, so seeing `nvidia-*-cu12` packages in the installation log is expected.

### uv projects and workspaces

For a managed installation, declare the dependencies and indexes in `pyproject.toml`. 
This lets `uv sync` recreate the environment from `uv.lock`.
Packages installed manually with `uv pip install` can disappear on the next sync.

#### Single project

For a new validation project, put this file next to `rbfe.py`.
In an existing project, merge the dependencies and uv tables into your existing configuration.
The Python range below limits this example to the version tested here.

```toml
[project]
name = "openfe-validation"
version = "0.1.0"
requires-python = ">=3.12,<3.13"
dependencies = [
    "openfe-pypi",
    "openmm==8.4.0.post2",
    "openmm-cuda-12==8.4.0.post2; sys_platform == 'linux' and platform_machine == 'x86_64'",
    "openmmforcefields",
    "torch",
]

[tool.uv.sources]
openmmforcefields = { index = "omsf" }
torch = { index = "pytorch-cpu" }

[[tool.uv.index]]
name = "omsf"
url = "https://pypi.omsf.io/simple/"
explicit = true

[[tool.uv.index]]
name = "pytorch-cpu"
url = "https://download.pytorch.org/whl/cpu"
explicit = true
```

- `torch` and `openmmforcefields` are listed directly so their sources are explicit.
  [uv's index settings](https://docs.astral.sh/uv/concepts/indexes/) reserve the two indexes for those packages.
  Other dependencies use PyPI by default.
- Keep the OpenMM and CUDA plugin versions in sync. 
  With uv 0.13.15 and OpenMM 8.4.0.post2, `uv lock` read a macOS wheel's metadata and omitted the CUDA plugin when given only `openmm[cuda12]`.
  The direct plugin dependency above includes it on Linux x86-64.

Run from the project root after editing `pyproject.toml`.

```bash
uv lock --python 3.12
uv sync --locked
uv pip check
```

## Verify the installation

For a managed project, run `source .venv/bin/activate` from the project or workspace root after syncing.
The quick installs already activate the environment.

The following check prints the package versions and assigns NAGL charges to ethanol.
Look for nine charges, one per atom including hydrogens.
A PyMBAR message about missing JAX is informational for this check.

```bash
python - <<'PYTHON'
from importlib.metadata import version
import openfe
import torch
from openff.toolkit import Molecule
from openff.toolkit.utils.nagl_wrapper import NAGLToolkitWrapper

for name in ("openfe-pypi", "openmmforcefields", "openmm", "openff-nagl", "torch"):
    print(name, version(name))
assert torch.version.cuda is None, "Expected CPU-only PyTorch"
mol = Molecule.from_smiles("CCO")
mol.assign_partial_charges(
    "openff-gnn-am1bcc-1.0.0.pt", toolkit_registry=NAGLToolkitWrapper()
)
assert mol.partial_charges is not None and len(mol.partial_charges) == mol.n_atoms
print(mol.partial_charges)
PYTHON
python -m openmm.testInstallation
```

- The OMSF wheel used for validation is `openmmforcefields 0.15.1+omsf.1`.
- **For a GPU run**, look for `CUDA - Successfully computed forces` in the OpenMM output.
  The final tolerance summary can pass even if CUDA failed.

## Run the workflow

For pip or `uv pip`, run from the repository root with the environment active.

```bash
python rbfe.py
```

For a single managed project, run from the directory containing `rbfe.py`.

```bash
uv run --locked python rbfe.py
```

## Sources

- The GB3 structure comes from [`proteinbenchmark` at commit `5c939a7`](https://github.com/openforcefield/proteinbenchmark/blob/5c939a796018ae9f103b59286cbb7a88d3dd9de4/proteinbenchmark/data/pdbs/gb3-1IGD.pdb).
