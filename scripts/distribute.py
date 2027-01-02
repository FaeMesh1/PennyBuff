"""Install an isolated skill, build two clean ZIPs, or assemble a full release."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
BUILD_EPOCH = 1767225600
SKILL_ID = "pennybuff"
DOWNLOAD = "downloads/pennybuff.zip"
CHECKSUM = DOWNLOAD + ".sha256"
# Pin reviewed images and editable scenes. Never normalize binary data.
SKILL_IMAGE = "agents/pennybuff.png"
ART_SHA256 = {
    "agents/pennybuff.png": "11eb1f7c12d7fecccc9f71d851785c4e72f06c029a8f02f61eb320f887c15d0f",
    "docs/assets/blueberry-express.blend": "42473d2e54a623f188a1eb23c2718c514f8b5fb87411a8b78ee77543504661dc",
    "docs/assets/blueberry-express.jpg": "3155df7453e69ad7e99b1f0a628d7d325a7ac90692574c62a00b9efa610f85da",
    "docs/assets/greenhouse.blend": "981881270e6fef0c6f4b5a6df1a350de3040115ccaf6b09a787501241a58151a",
    "docs/assets/greenhouse.jpg": "494f423916476ebe7bc6a351220970bf28625c772c8fff4d438219214363db19",
    "docs/assets/paper-pass.blend": "3fe7832fa7206ac42127d340c0d69085ae26199f50e7b910ea74c987df29a4e7",
    "docs/assets/paper-pass.jpg": "1ec54534b8379fc95d1a264575e3eeebc5162193e32bbc3303c5162a72135f55",
    "docs/assets/raindrop.jpg": "427deac6bce4e67681ab738e67bb537436ad431ed3b34d7e4003c04822bfc258",
    "docs/assets/shipyard-lookup-still.webp": "ab4643499f8c2e63b8215b0aa643646423b080773f2f08e2fe1a09fa3fe1f8af",
    "docs/assets/shipyard-lookup.webp": "cc1691db25fa2c36e97e848414b148fdea200dca3e6f7a7fcfd2984ecf31780d",
    "docs/assets/shipyard-palette-still.webp": "f1eb984262992734b0bf12d3f8cbb58d5dbb64e63baef166c100a18c458068b0",
    "docs/assets/shipyard-palette.webp": "84d501945f9c9f8630d63e43ff734b50b695757858abd6e99d503c70e28eb413",
    "docs/assets/shipyard-panel.webp": "333202a2f25d34ec672fe682294ae0cdb78396d8112b2a06972e1fca3d9a8f6f",
    "docs/assets/shipyard-still.webp": "9c87b5e495261efa4e9ff2fdfb20932fd88150f884e63e18426d556f0f7cd7ea",
    "docs/assets/shipyard.webp": "b1eb0a8be110b9aa3e72c5353452904ccba3884feb6195cb46bb2ebee13e0524",
    "docs/assets/whalebone.blend": "43d0e1c079557a1d94329129863591587315523bb6bf58ac0239f4c0d2a3e949",
    "docs/assets/whalebone.jpg": "2035014fa2f6c71007ef95ba81c3856d1c85e13f4c2aa88dad5ce59fa032d019",
}
MODULES = (
    "__init__",
    "__main__",
    "_version",
    "cli",
    "compose",
    "constraints",
    "library",
    "review",
    "scope",
    "server",
    "tools",
    "validation",
)
SKILL = (
    "SKILL.md",
    "agents/openai.yaml",
    SKILL_IMAGE,
    "scripts/agent.py",
    "LICENSE",
    "PROVENANCE.md",
    *(f"meshbrief/{module}.py" for module in MODULES),
    "meshbrief/py.typed",
    "meshbrief/data/__init__.py",
    "meshbrief/data/studies.json",
    "meshbrief/data/palettes.json",
)
SOURCE = (
    *SKILL,
    *(name for name in ART_SHA256 if name != SKILL_IMAGE),
    DOWNLOAD,
    CHECKSUM,
    "install.py",
    ".gitattributes",
    ".gitignore",
    ".github/workflows/ci.yml",
    "AGENTS.md",
    "README.md",
    "README.zh-CN.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "pyproject.toml",
    "MANIFEST.in",
    "docs/agents.md",
    "docs/assets/astra-high-dark.svg",
    "docs/assets/astra-high-narrow-dark.svg",
    "docs/assets/astra-high-narrow.svg",
    "docs/assets/astra-high.svg",
    "docs/assets/astra-max-dark.svg",
    "docs/assets/astra-max-narrow-dark.svg",
    "docs/assets/astra-max-narrow.svg",
    "docs/assets/astra-max.svg",
    "docs/assets/pennybuff-dark.svg",
    "docs/assets/pennybuff.svg",
    "docs/assets/scores-dark.svg",
    "docs/assets/scores-narrow-dark.svg",
    "docs/assets/scores-narrow.svg",
    "docs/assets/scores.svg",
    "docs/benchmarks.md",
    "docs/gallery.md",
    "docs/gallery.json",
    "docs/flash-max.md",
    "docs/flash-usage.csv",
    "docs/scores.csv",
    "docs/shipyard-request.txt",
    "docs/shipyard.md",
    "docs/review.md",
    "docs/design.md",
    "examples/conversation.md",
    "examples/client.py",
    "examples/replay.py",
    "examples/mcp.json",
    "examples/review.py",
    "scripts/distribute.py",
    "scripts/figures.py",
    "tests/test_writing.py",
    "tests/test_review.py",
    "tests/test_interfaces.py",
    "tests/test_mcp.py",
    "tests/test_distribution.py",
    "tests/test_install.py",
    "tests/test_showcase.py",
    "tests/fixtures/briefs.json",
)
# The allowlist is the primary boundary. These checks catch accidental additions inside a file.
CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")
CHINESE_PAGE = re.compile(r"(?:(?:PennyBuff|meshbrief)-\d+\.\d+\.\d+/)?README\.zh-CN\.md")
LANGUAGE_LINK = '<a href="README.zh-CN.md">\u7b80\u4f53\u4e2d\u6587</a>'
SUSPICIOUS = re.compile(
    r"[A-Za-z]:[\\/]+(?:Users|Documents and Settings)[\\/]|"
    r"/(?:home|Users)/[^/\s]+/|\bsk-(?:proj-)?[a-z0-9_-]{16,}|"
    r"\b(?:ghp_|github_pat_)\w{22,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(?:api[_-]?key|access[_-]?token|password)\s*[:=]\s*['\"]?[a-z0-9_./+-]{14,}",
    re.I,
)


def safe_bytes(name: str, raw: bytes) -> bytes:
    """Fail closed for binary payloads, unexpected paths and sensitive text."""
    rel = PurePosixPath(name)
    if rel.is_absolute() or ".." in rel.parts or "\\" in name or ":" in name:
        raise ValueError(f"Invalid archive member {name}.")
    if any(p in {".git", "__pycache__", ".env", ".venv", "node_modules"} for p in rel.parts):
        raise ValueError(f"Unexpected directory in {name}.")
    if rel.suffix in {".pyc", ".pyo", ".log", ".sqlite", ".db", ".env", ".bin", ".safetensors"}:
        raise ValueError(f"Unexpected file type in {name}.")
    # A source archive adds a single top-level package directory.
    asset = rel.as_posix()
    if asset not in ART_SHA256 and len(rel.parts) > 1:
        asset = PurePosixPath(*rel.parts[1:]).as_posix()
    if rel.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".blend"}:
        if hashlib.sha256(raw).hexdigest() != ART_SHA256.get(asset):
            raise ValueError(f"Missing or mismatched review digest for {name}.")
        return raw
    if rel.as_posix() == DOWNLOAD or rel.as_posix().endswith("/" + DOWNLOAD):
        # Only the exact bundle regenerated from reviewed skill inputs is allowed.
        if raw != skill_download():
            raise ValueError("Skill ZIP differs from source. Run scripts/distribute.py refresh.")
        return raw
    if rel.as_posix() == CHECKSUM or rel.as_posix().endswith("/" + CHECKSUM):
        if raw != archive_checksum(skill_download()):
            raise ValueError("Stale skill checksum. Run scripts/distribute.py refresh.")
        return raw
    body = raw.decode("utf-8")
    if "\0" in body or SUSPICIOUS.search(body):
        raise ValueError(f"Inspect {name} for private data or binary content.")
    # The English README is also embedded in Python distribution metadata.
    if rel.name in {"README.md", "PKG-INFO", "METADATA"}:
        body = body.replace(LANGUAGE_LINK, "")
    if not CHINESE_PAGE.fullmatch(name) and CJK.search(body):
        raise ValueError(f"Inspect {name} for unexpected non-English text.")
    return raw


def collect(names: tuple[str, ...]) -> dict[str, bytes]:
    result = {}
    for name in sorted(names):
        f = ROOT / name
        if f.is_symlink() or not f.is_file() or not f.resolve().is_relative_to(ROOT):
            raise ValueError(f"Missing or unsafe release input {name}.")
        raw = f.read_bytes()
        result[name] = safe_bytes(
            name, raw if name == DOWNLOAD or name in ART_SHA256 else raw.replace(b"\r\n", b"\n")
        )
    return result


def install(parent: Path) -> Path:
    """Install a new directory only. Never merge with or replace an existing skill."""
    content = collect(SKILL)
    parent = parent.expanduser().resolve()
    dest = parent / SKILL_ID
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(
            f"PennyBuff already exists at {dest}. The existing copy was preserved."
        )
    parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix=".pennybuff-", dir=parent) as tmp:
        stage = Path(tmp) / SKILL_ID
        for rel, body in content.items():
            p = stage / rel
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(body)
        if dest.exists() or dest.is_symlink():
            raise FileExistsError("Destination changed during installation.")
        stage.rename(dest)
    return dest


def zip_bytes(prefix: str, content: dict[str, bytes], *, stored: bool = False) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, body in sorted(content.items()):
            entry = zipfile.ZipInfo(f"{prefix}/{name}", (2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            if stored:
                z.writestr(entry, body, compress_type=zipfile.ZIP_STORED)
            else:
                z.writestr(entry, body, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def skill_download() -> bytes:
    """Store the small upload bundle verbatim so its bytes match across zlib versions."""
    return zip_bytes(SKILL_ID, collect(SKILL), stored=True)


def archive_checksum(data: bytes) -> bytes:
    return f"{hashlib.sha256(data).hexdigest()}  {Path(DOWNLOAD).name}\n".encode("ascii")


def refresh_download() -> Path:
    """Regenerate the tracked skill archive and its checksum from the same bytes."""
    target = ROOT / DOWNLOAD
    checksum = ROOT / CHECKSUM
    for path in (target, checksum):
        if path.parent.is_symlink() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError("Refusing an indirect download destination.")
    data = skill_download()
    target.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / target.name
        staged.write_bytes(data)
        digest = Path(tmp) / checksum.name
        digest.write_bytes(archive_checksum(data))
        staged.replace(target)
        digest.replace(checksum)
    return target


def verify(path: Path) -> None:
    names = set()

    def check(name: str, payload: bytes) -> None:
        if name.casefold() in names:
            raise ValueError(f"Repeated member {name}.")
        names.add(name.casefold())
        safe_bytes(name, payload)

    if path.name.endswith(".tar.gz"):
        with tarfile.open(path, "r:gz") as archive:
            for member in archive:
                if member.isdir():
                    continue
                stream = archive.extractfile(member) if member.isfile() else None
                if stream is None:
                    raise ValueError("Unexpected non-file in the source archive.")
                check(member.name, stream.read())
    else:
        with zipfile.ZipFile(path) as z:
            for entry in z.infolist():
                if entry.is_dir():
                    continue
                if (entry.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ValueError("Symlinks are forbidden in release archives.")
                check(entry.filename, z.read(entry))
    for required in (
        "meshbrief/data/studies.json",
        "meshbrief/data/palettes.json",
        "meshbrief/compose.py",
        "meshbrief/constraints.py",
        "license",
    ):
        if not any(n == required or n.endswith("/" + required) for n in names):
            raise ValueError(f"Missing {required} in {path.name}.")


def normalize_source_archive(path: Path) -> None:
    """Remove local owner names and timestamps from a freshly built source distribution."""
    buf = io.BytesIO()
    with (
        tarfile.open(path, "r:gz") as source,
        gzip.GzipFile(fileobj=buf, mode="wb", filename="", mtime=BUILD_EPOCH) as compressed,
        tarfile.open(fileobj=compressed, mode="w", format=tarfile.PAX_FORMAT) as dest,
    ):
        for member in sorted(source, key=lambda entry: entry.name):
            if not (member.isdir() or member.isfile()):
                raise ValueError("Unsupported source archive member.")
            payload = source.extractfile(member) if member.isfile() else None
            member.uname = member.gname = ""
            member.uid = member.gid = 0
            member.mtime = BUILD_EPOCH
            member.mode = 0o755 if member.isdir() else 0o644
            member.pax_headers = {}
            dest.addfile(member, payload)
    path.write_bytes(buf.getvalue())


def bundle(out: Path, *, distribution: bool = False) -> list[Path]:
    """Build from an explicit snapshot. Ignore local files outside the release manifest."""
    source = collect(SOURCE)
    version = tomllib.loads(source["pyproject.toml"].decode())["project"]["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a three-part version.")
    out = out.expanduser().resolve()
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(prefix="meshbrief-build-") as tmp:
        work = Path(tmp)
        artifacts = work / "artifacts"
        artifacts.mkdir()
        prefix = f"PennyBuff-{version}"
        (artifacts / f"{prefix}-source.zip").write_bytes(zip_bytes(prefix, source))
        (artifacts / f"{prefix}-skill.zip").write_bytes(source[DOWNLOAD])
        if distribution:
            stage = work / "source"
            for rel, payload in source.items():
                target = stage / rel
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_bytes(payload)
            env = {**os.environ, "SOURCE_DATE_EPOCH": str(BUILD_EPOCH)}
            env.pop("PYTHONDONTWRITEBYTECODE", None)
            subprocess.run(
                [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(artifacts)],
                cwd=stage,
                env=env,
                check=True,
            )
            if (
                len(list(artifacts.glob("*.whl"))) != 1
                or len(list(artifacts.glob("*.tar.gz"))) != 1
            ):
                raise ValueError("Expected exactly one wheel and one source distribution.")
            normalize_source_archive(next(artifacts.glob("*.tar.gz")))
        manifest = []
        for file in sorted(artifacts.iterdir()):
            verify(file)
            digest = hashlib.sha256(file.read_bytes()).hexdigest()
            manifest.append(f"{digest}  {file.name}\n")
        (artifacts / "SHA256SUMS").write_bytes("".join(manifest).encode("ascii"))
        destinations = [out / f.name for f in sorted(artifacts.iterdir())]
        for dest in destinations:
            if dest.exists() or dest.is_symlink():
                raise FileExistsError(
                    f"Refusing to overwrite {dest}. Choose a fresh output directory."
                )
        for dest in destinations:
            with (artifacts / dest.name).open("rb") as src, dest.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        return destinations


PROJECTS = {
    "claude": ".claude",
    "codex": ".agents",
    "dsh": ".dsh",
    "workbuddy": ".codebuddy",
    "shared": ".agents",
}
HOMES = {
    "claude": ("CLAUDE_CONFIG_DIR", ".claude"),
    "hermes": ("HERMES_HOME", ".hermes"),
    "dsh": ("DSH_HOME", ".dsh"),
}


def skills_directory(agent: str, project: Path | None) -> Path:
    """Resolve the selected host's skill root without creating any directories."""
    if project is not None:
        if agent not in PROJECTS:
            raise ValueError("For a Hermes profile set HERMES_HOME or use --parent.")
        project = project.expanduser().resolve()
        if not project.is_dir():
            raise ValueError(f"Choose an existing project folder. Missing folder: {project}")
        return project / PROJECTS[agent] / "skills"
    if agent == "workbuddy":
        raise ValueError("Use workbuddy --project PATH or import downloads/pennybuff.zip.")
    if agent in ("codex", "shared"):
        return Path.home() / ".agents" / "skills"
    variable, default = HOMES[agent]
    base = os.getenv(variable)
    root = Path(base).expanduser() if base else Path.home() / default
    if not root.is_absolute():
        raise ValueError(f"Set {variable} to an absolute path or pass --parent instead.")
    return root / "skills"


def install_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "agent",
        nargs="?",
        choices=sorted(PROJECTS.keys() | HOMES.keys()),
        help="Choose an agent. Use shared for agents that read ~/.agents/skills.",
    )
    parser.add_argument(
        "--project", type=Path, help="Use this workspace only (required for WorkBuddy)."
    )
    parser.add_argument(
        "--parent", type=Path, help="Choose a skills directory instead of an agent."
    )


def run_install(args: argparse.Namespace) -> int:
    if args.parent is not None:
        if args.agent or args.project:
            raise ValueError("Use --parent alone, without an agent or --project.")
        parent = args.parent
    elif args.agent:
        parent = skills_directory(args.agent, args.project)
    else:
        raise ValueError("Choose an agent or pass --parent. See python install.py --help.")
    if args.agent == "dsh":
        shared = (
            (
                Path(args.project).expanduser() / ".agents"
                if args.project
                else Path(os.environ.get("DSH_AGENTS_HOME") or Path.home() / ".agents").expanduser()
            )
            / "skills"
            / SKILL_ID
        )
        if (shared / "SKILL.md").is_file():
            print(f"DeepSeek Harness already reads {shared}. No files changed.")
            return 0
    destination = install(parent)
    print(f"Installed PennyBuff in {destination}")
    print("Open a new chat and ask PennyBuff to write a 3D modeling prompt.")
    return 0


def install_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Install PennyBuff for one agent.")
    install_arguments(parser)
    args = parser.parse_args(argv)
    if not args.agent and args.parent is None:
        parser.print_help()
        return 2
    try:
        return run_install(args)
    except (OSError, ValueError) as err:
        print(str(err), file=sys.stderr)
        return 1


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="action", required=True)
    install_arguments(sub.add_parser("install", help="Install PennyBuff for a selected agent."))
    sub.add_parser("refresh", help="Rebuild the tracked PennyBuff upload ZIP.")
    for command in ("bundle", "release"):
        item = sub.add_parser(
            command,
            help="Build clean ZIPs." if command == "bundle" else "Also build the wheel and sdist.",
        )
        item.add_argument("--out", type=Path, default=ROOT / "dist")
    args = p.parse_args()
    try:
        if args.action == "install":
            return run_install(args)
        if args.action == "refresh":
            print(refresh_download())
        else:
            for f in bundle(args.out, distribution=args.action == "release"):
                print(f)
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        print(str(err), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
