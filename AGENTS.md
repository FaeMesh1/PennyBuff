# Working in PennyBuff

For a request to write or edit a 3D modeling prompt, follow [SKILL.md](SKILL.md). Use the conversation as the source of truth. Default to the finished English prompt alone in chat. If the user asks about the code, documentation, evaluation or installation, answer that request normally.

For development, keep the core callable with Python 3.11 and the standard library. Keep optional MCP imports out of the core import path. Make tool changes in `meshbrief/tools.py` and test both the Python dispatcher and stdio transport. Keep example material original and free of private details.

Run `python -m unittest discover -s tests -v`. With development dependencies installed, run `python -m ruff check .`, `python -m ruff format --check .` and `python -m mypy meshbrief scripts examples tests install.py`. Update the explicit lists in `scripts/distribute.py` for new release files. After changing skill inputs, rebuild the checked-in ZIP and checksum with `python scripts/distribute.py refresh` before testing.
