# Contributing to PennyBuff

Start with a small reproducible commission. For a routing bug, include the intended scope and the unexpected match. For a writing change, show how the revised guidance changes a concrete design decision. Use invented briefs and original examples.

## Development

Use a Python 3.11+ virtual environment at the source root.

```sh
python -m pip install -e ".[dev,mcp]"
python -m ruff format --check .
python -m ruff check .
python -m mypy meshbrief scripts examples tests install.py
python -m unittest discover -s tests -v
```

Core tests can run without optional dependencies. Checks for the MCP SDK, JSON Schema and YAML run when their packages are present. Avoid adding external services to the test suite.

## Adding a study

Use a stable lowercase ID, one scope, English tags, one transferable principle and a concrete example you can distribute. Prefer an observable decision about mass, use, support or finish. Keep copied posts, creator handles, images, private data and brand-specific assets out of the library. Describe the origin of new contributions in [PROVENANCE.md](PROVENANCE.md). For palette records, supply four distinct hex samples and names, a family and a supported composition.

Add regression cases for nearby subjects as well as the new target. For example, a rule for floating villages should still allow a single floating house. Update counts in tests and documentation when the library grows.

## Examples and benchmarks

For a rendered example, keep the original request, the English prompt and the name of the downstream modeling tool together. Credit any edits to the prompt or model. A prompt score applies only to the text. Keep review panels separate and report failures as well as successes.

Regenerate the charts with `python scripts/figures.py`. Compare the light, dark and narrow versions. For artwork, review the export for paths and metadata. Check Blender scenes with automatic script execution disabled. Exclude embedded scripts, drivers and external resources. Add the reviewed asset and its SHA-256 to `ART_SHA256` in `scripts/distribute.py`. Gallery art belongs in the source package. The installable skill includes only its icon.

## Release

When you change a file in the skill, run `python scripts/distribute.py refresh` before testing. Commit both `downloads/pennybuff.zip` and `downloads/pennybuff.zip.sha256` with the source. The README links to this upload bundle. CI compares it byte for byte with the allowed skill files.

Check that `pyproject.toml` and `meshbrief/_version.py` agree. Review the allowlists in `scripts/distribute.py`. From a tested checkout with the development extras installed, use a fresh output directory.

```sh
python scripts/distribute.py release --out dist
```

This builds a skill ZIP and a source ZIP, then builds a wheel through the source distribution in a temporary directory. It verifies the contents and writes `SHA256SUMS`. Use `bundle` instead of `release` to create just the two ZIPs and checksums with the standard library. Existing files with the same names are preserved.

Inspect the extracted skill. Install the wheel in an empty environment and run the sample commands from outside the repository. Check any change to the response contract with an actual agent. Document remaining limitations. No distribution command uploads or publishes files.
