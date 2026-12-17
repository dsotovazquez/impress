## Python Environment Setup

Run these commands from the project root, where `pyproject.toml` is located.

### 1. Create a Python 3.12 virtual environment

```bash
/opt/homebrew/bin/python3.12 -m venv .venv312
```

### 2. Activate the environment

```bash
source .venv312/bin/activate
```

Activate it whenever you open a new terminal to work on the project.

### 3. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 4. Install the project and its dependencies

```bash
python -m pip install -e .
```

This command reads `pyproject.toml`, installs the declared dependencies,
and installs the `impress_ml` package in editable mode.

Changes to your Python source files are available without reinstalling
the package. Restart the notebook kernel or use autoreload to reload
previously imported modules.

### 5. Install notebook and testing tools

```bash
python -m pip install ipykernel pytest
```

### 6. Select the kernel in VS Code

Open a notebook and select:

**Select Kernel → Python Environments → .venv312**

### 7. Verify the installation

Run this code in a notebook cell:

```python
import sys
import impress_ml

print(sys.executable)
print(impress_ml.__file__)
```

The interpreter should belong to `.venv312`, and the package should
point to `src/impress_ml`.

### Updating dependencies

After adding or changing dependencies in `pyproject.toml`, run:

```bash
python -m pip install -e .
```
