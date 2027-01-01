# Installation

Anagraphe consists of two Python distributions, kept in one repository: the read distribution `anagraphe-read`, in `packages/read-python`, and the command line `anagraphe`, at the root. The command line requires the read distribution by name and by exact version, `anagraphe-read==<version>`. Neither distribution is published on a package index. Python 3.12 or later is required.

## Install for development

To install the runtime, test, type-checking, and documentation tools, with the read distribution of the clone in editable mode, create the environment from its declaration:

```sh
conda env create -f environment.yml
conda activate anagraphe
```

To install the root in editable mode, with the package `anagraphe` and the executable `anagraphe`, run the command below:

```sh
pip install -e .
```

The findings logs of Anagraphe are written with the package `elenchos-profile` of Elenchos. Each log is checked by the tests with the same package. That package is pinned at one commit in the file `environment.yml`.

## Pin the distributions in a consumer

A tool that only reads records should pin the read distribution alone, as stated in the [README of the read distribution](https://github.com/esther-poniatowski/anagraphe/blob/main/packages/read-python/README.md).

A repository that runs the command line must pin both distributions at the same commit, because the command line imports internal modules of the read distribution. These requirements can be declared in the `pip` section of the `environment.yml` of the consumer, or in the `dependencies` of its `pyproject.toml`. Anagraphe requires Hodegos, Kleisis and Merismos by version ranges, and these packages cannot be found by pip on any index, so their commits must also be named by the consumer:

```text
hodegos @ git+https://github.com/esther-poniatowski/hodegos.git@<commit>
kleisis @ git+https://github.com/esther-poniatowski/kleisis.git@<commit>
merismos @ git+https://github.com/esther-poniatowski/merismos.git@<commit>
anagraphe-read @ git+https://github.com/esther-poniatowski/anagraphe.git@<commit>#subdirectory=packages/read-python
anagraphe @ git+https://github.com/esther-poniatowski/anagraphe.git@<commit>
```

The dependency of the command line on the read distribution is satisfied by the requirement `anagraphe-read`. When the command line is named alone by a consumer, pip stops with an error naming the version pinned by the command line:

```text
ERROR: No matching distribution found for anagraphe-read==0.3.0
```
