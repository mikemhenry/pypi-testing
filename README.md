# Validation Repo

This repo tests to make sure an RBFE workflow will work using OpenFE (and openff-nagl charges) installed from PyPI.

# Installation

Install using pip:

```bash
$ pip install openfe-pypi openmm[cuda12] --extra-index-url https://pypi.omsf.io/simple/ --extra-index-url https://download.pytorch.org/whl/cpu
```

Run the workflow:

```bash
$ python rbfe.py
```

# Sources

* GB3 PDB from [`proteinbenchmark`](https://github.com/openforcefield/proteinbenchmark/blob/5c939a796018ae9f103b59286cbb7a88d3dd9de4/proteinbenchmark/data/pdbs/gb3-1IGD.pdb)

Other files from `openfe fetch rbfe-tutorial`
