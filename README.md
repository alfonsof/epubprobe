# epubProbe utility in Python

**epubprobe** is a zero-dependency Python CLI tool built on the standard library to extract metadata and internal structure details from **EPUB** and **EPUB 3** files.

### Extracted Information
- EPUB publication metadata (such as title, creator, language, and identifiers)
- Internal archive layout, OPF manifest, and spine structure

## Requirements

- **Python**: 3.x
- **Packages**: standard library only; no third-party Python packages or external binaries required.

## Use a Virtual Environment

A Python environment is a self-contained directory that includes a specific version of Python and a set of installed packages. It is recommended using Python virtual environments for each project.

1. Create a virtual environment

  Open your terminal and run:

  ```bash
  python -m venv .venv
  ```

  This creates a folder named `.venv` containing the environment.

2. Activate the environment

 On Windows:

 ```bash
.venv\Scripts\activate
 ```

 On macOS/Linux:

 ```bash
 source .venv/bin/activate
 ```

 Once activated, your terminal will show the environment name, like this:

 ```bash
 (.venv) $
 ```

3. Install packages inside the environment

 Now you can install packages without affecting your global Python setup:

 ```bash
 pip install example-package
 ```

4. Deactivate the environment

 When you're done, simply run:

 ```bash
 deactivate
 ```

## Install library packages

This Python application has no external package dependencies.

It takes advantage of the fact that an EPUB is actually a ZIP file, so it uses only the native zipfile and xml.etree.ElementTree modules.

## Using the utility

* This utility allows to read information from a EPUB file.

* Run the utility:

  ```bash
  python epubprobe.py <epub_file_name>
  ```

## Using the code

* The application has these components:

  ```bash
  epubprobe/
  ├── epubprobe.py  
  └── epub_metadata_parser.py
  ```

  * `epubprobe.py`: Main application that manages to get information from a epub file using `epub_metadata_parser.py`.
  * `epub_metadata_parser.py`: It contains the classes to read information from a epub file.
  
* The application shows how to manage the internal format of EPUB files.

## Running Tests

This project includes unit tests to verify the functionality of the script.

### Using the standard library test runner

From the project root:

```bash
python -m unittest discover -s tests -v
```

### Optional: using pytest

If you prefer pytest, install it first in your virtual environment:

```bash
pip install pytest
```

Execute the tests:

```bash
pytest -q
```

## License

This code is released under the MIT License. See LICENSE file.