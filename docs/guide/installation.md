# Installation

Anagraphe consists of two Python distributions, kept in one repository: the read distribution
`anagraphe-read`, in `packages/read-python`, and the command line `anagraphe`, at the root. The
command line requires the read distribution by name and by exact version,
`anagraphe-read==<version>`. Neither distribution is published on a package index. Python 3.12 or
later is required.

## Install for development

The environment declaration installs the runtime, test, type-checking, and documentation tools, and
the read distribution of the clone in editable mode:

```sh
conda env create -f environment.yml
conda activate anagraphe
```

The command below installs the root in editable mode, with the package `anagraphe` and the
executable `anagraphe`:

```sh
pip install -e .
```

The tests check the findings logs with the profile interface of Elenchos, which the environment
declaration installs at a pinned commit. The extra `test` declares the range of Elenchos that the
tests accept.

## Pin the distributions in a consumer

When a tool only reads records, the tool pins the read distribution alone, as the
[README of the read distribution](https://github.com/esther-poniatowski/anagraphe/blob/main/packages/read-python/README.md) states.

When a repository runs the command line, the repository pins both distributions at the same commit.
The command line imports internal modules of the read distribution, so the two distributions must be
installed from the same commit. The `pip` section of the `environment.yml` of the consumer, or the
`dependencies` of its `pyproject.toml`, holds these requirements. Anagraphe requires Hodegos, Kleisis
and Merismos by version ranges, and pip finds them on no index, so the consumer also names their
commits:

```text
hodegos @ git+https://github.com/esther-poniatowski/hodegos.git@<commit>
kleisis @ git+https://github.com/esther-poniatowski/kleisis.git@<commit>
merismos @ git+https://github.com/esther-poniatowski/merismos.git@<commit>
anagraphe-read @ git+https://github.com/esther-poniatowski/anagraphe.git@<commit>#subdirectory=packages/read-python
anagraphe @ git+https://github.com/esther-poniatowski/anagraphe.git@<commit>
```

The requirement `anagraphe-read` satisfies the dependency of the command line on it. When a
consumer names the command line alone, pip stops with an error naming the version that the command
line pins:

```text
ERROR: No matching distribution found for anagraphe-read==0.3.0
```
