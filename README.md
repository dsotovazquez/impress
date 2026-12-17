## Local installation and notebook kernel

Use **Python 3.12** and run the following commands from the repository root. The virtual environment folder name does not determine its Python version.

### 1. Create a virtual environment

```bash
python3.12 --version
python3.12 -m venv .venv
```

### 2. Install the project

Install the package in editable mode so changes under `src/impress_ml/` are available without reinstalling.

```bash
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -e .
```

### 3. Register the Jupyter kernel

```bash
./.venv/bin/python -m pip install ipykernel

./.venv/bin/python -m ipykernel install \
    --user \
    --name impress-ml \
    --display-name "Python 3.12 (impress-ml)"
```

### 4. Select the kernel in VS Code

Open a notebook under `notebooks/`, click **Select Kernel**, and choose **Python 3.12 (impress-ml)**.

Run this cell to verify the interpreter and package location:

```python
import sys
import impress_ml

print(sys.executable)
print(impress_ml.__file__)
```

Expected paths:

```text
<repository>/.venv/bin/python
<repository>/src/impress_ml/__init__.py
```

### 5. Import shared modules

The distribution is named `impress-ml`, while the Python import package is named `impress_ml`.

```python
from impress_ml import data_loading, evaluation, preprocessing
from impress_ml import logging as impress_logging
```

Restart the notebook kernel after modifying modules that have already been imported.

### Git exclusions

Add these entries to `.gitignore`:

```gitignore
.venv/
.venv312/
__pycache__/
*.py[cod]
*.egg-info/
.ipynb_checkpoints/
```

### Importing shared modules in notebooks

After installing the project with `pip install -e .`, modules under `src/impress_ml/` can be imported from any notebook without modifying `sys.path`.

Import entire modules:

```python
from impress_ml import data
from impress_ml import data_loading
from impress_ml import evaluation
from impress_ml import plotting
from impress_ml import preprocessing
```

To distinguish the project's logging module from Python's standard `logging` module, use an alias:

```python
from impress_ml import logging as impress_logging
```

You can also import individual functions using their actual names:

```python
from impress_ml.module_name import function_name
```

The installation name is **`impress-ml`**; the Python import name is **`impress_ml`**.

Restart the notebook kernel after changing modules that have already been imported.

