#!/usr/bin/env python3
"""frt-packages registry tool.

The catalog is one file, index.json. It is never edited by hand: it is built
from the per-package records in packages/<name>.toml (added by pull request)
by asking the package's own git repository which version tags it has.

usage:
  python3 tools/registry.py validate          # check packages/*.toml (CI, PRs)
  python3 tools/registry.py build [--out F]   # regenerate index.json
  python3 tools/registry.py check             # exit 1 if index.json is stale
options:
  --root DIR     registry checkout (default: the directory above tools/)
  --packages D   package record directory (default: <root>/packages)
  --tags-cmd CMD how tags are read; "git" (default) or "fixture" (tests)
"""

import argparse
import json
import os
import re
import subprocess
import sys

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    sys.exit("registry: Python 3.11 or newer is needed (tomllib)")

SCHEMA = 1
SOURCE = "frt-packages"
CATALOG_REPO = "beyip/frt-packages"   # the repository this file lives in
TAG_SEP = "-v"                        # a release tag: "<name>-v1.2.3"

NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{1,49}$")
REPO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*/[A-Za-z0-9._-]+$")
SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")
RESERVED = {"std", "frt", "core"}

REQUIRED = ("name", "description", "license")
ALLOWED = {
    "name",
    "repo",
    "path",
    "description",
    "license",
    "keywords",
    "homepage",
    "official",
    "git",
    "yanked",
}


# ------------------------------------------------------------------ versions
def parse_version(text):
    """'v1.2.3' -> (1, 2, 3, '')  ·  '1.2.3-rc.1' -> (1, 2, 3, 'rc.1')"""
    m = SEMVER_RE.match(text.strip())
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4) or "")


def version_key(v):
    major, minor, patch, pre = v
    # a release sorts above its pre-releases: '' > 'rc.1'
    return (major, minor, patch, (1, "") if not pre else (0, pre))


def version_str(v):
    major, minor, patch, pre = v
    return f"{major}.{minor}.{patch}" + (f"-{pre}" if pre else "")


# ------------------------------------------------------------------ records
class Record:
    def __init__(self, path, data):
        self.path = path
        self.dir = os.path.dirname(path)
        self.data = data
        self.errors = []

    def err(self, msg):
        self.errors.append(f"{self.path}: {msg}")

    def get(self, key, default=None):
        return self.data.get(key, default)

    @property
    def name(self):
        return self.data.get("name")

    @property
    def repo(self):
        return self.data.get("repo")

    def repo_name(self):
        return self.data.get("repo") or CATALOG_REPO

    def subdir(self):
        return self.data.get("path") or f"pkgs/{self.name}"

    def tag_prefix(self):
        return f"{self.name}{TAG_SEP}"

    def git_url(self):
        if self.data.get("git"):
            return self.data["git"]
        if self.repo_name() == CATALOG_REPO:
            return None  # this repository, read from the checkout
        return f"https://github.com/{self.repo_name()}"


def load_records(packages_dir):
    records = []
    if not os.path.isdir(packages_dir):
        return records
    for entry in sorted(os.listdir(packages_dir)):
        if not entry.endswith(".toml"):
            continue
        path = os.path.join(packages_dir, entry)
        try:
            with open(path, "rb") as f:
                data = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            bad = Record(path, {})
            bad.err(f"cannot be read as TOML: {exc}")
            records.append(bad)
            continue
        records.append(Record(path, data))
    return records


def validate_records(records, extra_allowed=()):
    """Checks the rules of CONTRIBUTING.md; returns the number of errors."""
    errors = []
    seen_names = {}
    seen_repos = {}
    for rec in records:
        if not rec.data:
            errors.extend(rec.errors)
            continue
        where = os.path.basename(rec.path)
        unknown = set(rec.data) - ALLOWED - set(extra_allowed)
        if unknown:
            rec.err("unknown key(s): " + ", ".join(sorted(unknown)))
        for key in REQUIRED:
            if not isinstance(rec.data.get(key), str) or not rec.data.get(key, "").strip():
                rec.err(f"'{key}' is required and must be a non-empty string")
        name = rec.data.get("name")
        if isinstance(name, str):
            if not NAME_RE.match(name):
                rec.err("'name' must match ^[a-z][a-z0-9_-]{1,49}$")
            elif name in RESERVED:
                rec.err(f"'{name}' is reserved")
            elif where != f"{name}.toml":
                rec.err(f"the file must be named {name}.toml")
            elif name in seen_names:
                rec.err(f"'name' is already used by {seen_names[name]}")
            else:
                seen_names[name] = where
        path = rec.data.get("path")
        if path is not None and not isinstance(path, str):
            rec.err("'path' must be a string")
        repo = rec.data.get("repo")
        if isinstance(repo, str):
            if not REPO_RE.match(repo):
                rec.err("'repo' must be of the form user/repository")
            elif repo.lower() in seen_repos:
                rec.err(f"'repo' is already listed by {seen_repos[repo.lower()]}")
            else:
                seen_repos[repo.lower()] = where
        desc = rec.data.get("description")
        if isinstance(desc, str) and len(desc.strip()) > 200:
            rec.err("'description' must be at most 200 characters")
        license_ = rec.data.get("license")
        if isinstance(license_, str) and license_.strip().upper() == "NOASSERTION":
            rec.err("'license' must name a real license (SPDX identifier)")
        kw = rec.data.get("keywords")
        if kw is not None:
            if not isinstance(kw, list) or not all(isinstance(k, str) and k.strip() for k in kw):
                rec.err("'keywords' must be a list of non-empty strings")
            elif len(kw) > 10:
                rec.err("'keywords' may have at most 10 entries")
        yanked = rec.data.get("yanked")
        if yanked is not None:
            if not isinstance(yanked, list) or not all(isinstance(y, str) for y in yanked):
                rec.err("'yanked' must be a list of version strings")
            else:
                for y in yanked:
                    if not parse_version(y):
                        rec.err(f"'yanked' has a version that is not x.y.z: {y}")
        if "official" in rec.data and not isinstance(rec.data["official"], bool):
            rec.err("'official' must be true or false")
        if "homepage" in rec.data and not isinstance(rec.data["homepage"], str):
            rec.err("'homepage' must be a string")
        if "git" in rec.data and not isinstance(rec.data["git"], str):
            rec.err("'git' must be a string")
        errors.extend(rec.errors)
    return len(errors)


# ------------------------------------------------------------------ tags
def tags_from_git(url, timeout=60):
    """[(tag, commit)] for the semver tags of a repository, newest last."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    proc = subprocess.run(
        ["git", "ls-remote", "--tags", "--refs", url],
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git ls-remote failed for {url}: {proc.stderr.strip()}")
    peeled = {}
    proc2 = subprocess.run(
        ["git", "ls-remote", "--tags", url],
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )
    if proc2.returncode == 0:
        for line in proc2.stdout.splitlines():
            if "\t" in line:
                sha, ref = line.split("\t", 1)
                if ref.endswith("^{}"):
                    peeled[ref[: -len("^{}")]] = sha
    out = []
    for line in proc.stdout.splitlines():
        if "\t" not in line:
            continue
        sha, ref = line.split("\t", 1)
        if not ref.startswith("refs/tags/"):
            continue
        tag = ref[len("refs/tags/") :]
        out.append((tag, peeled.get(ref, sha)))
    return out


def tags_from_fixture(record):
    """Tests: the record may carry { tags = [{ tag, commit }] }."""
    return [(t["tag"], t["commit"]) for t in record.get("tags", [])]


# ------------------------------------------------------------------ index
def local_tags(root):
    """[(tag, commit)] of this repository (the catalog holds the packages)."""
    return tags_from_git(os.path.abspath(root))


def tags_for(rec, root, cache):
    """The release tags of one package: "<name>-v1.2.3" in this repository, or
    in the package repository that the record names."""
    url = rec.git_url()
    key = url or os.path.abspath(root)
    if key not in cache:
        cache[key] = local_tags(root) if url is None else tags_from_git(url)
    prefix = rec.tag_prefix()
    return [(t, c) for t, c in cache[key] if t.startswith(prefix) and parse_version(t[len(prefix) :])]


def build_index(records, root=".", tags_source="git", keep_record_keys=("tags",)):
    packages = []
    tag_cache = {}
    for rec in records:
        if rec.errors and not rec.data:
            continue
        versions = []
        yanked = set(rec.get("yanked", []) or [])
        try:
            tags = tags_from_fixture(rec) if tags_source == "fixture" else tags_for(rec, root, tag_cache)
        except Exception as exc:  # network, missing repo, no git
            rec.err(str(exc))
            tags = []
        for tag, commit in tags:
            parsed = parse_version(tag[len(rec.tag_prefix()) :])
            if not parsed:
                continue
            vstr = version_str(parsed)
            versions.append(
                {
                    "version": vstr,
                    "tag": tag,
                    "commit": commit,
                    "pre": bool(parsed[3]),
                    "yanked": vstr in yanked,
                }
            )
        if yanked - {v["version"] for v in versions}:
            missing = ", ".join(sorted(yanked - {v["version"] for v in versions}))
            rec.err(f"'yanked' names versions with no matching tag: {missing}")
        versions.sort(key=lambda v: version_key(parse_version(v["version"])))
        releases = [v for v in versions if not v["pre"] and not v["yanked"]]
        latest = (releases or versions or [None])[-1]
        entry = {
            "name": rec.name,
            "repo": rec.repo_name(),
            "path": rec.subdir(),
            "description": rec.get("description", ""),
            "license": rec.get("license", ""),
            "latest": latest["version"] if latest else None,
            "versions": versions,
        }
        if rec.get("keywords"):
            entry["keywords"] = list(rec.get("keywords"))
        if rec.get("homepage"):
            entry["homepage"] = rec.get("homepage")
        if rec.get("official"):
            entry["official"] = True
        if rec.get("git"):
            entry["git"] = rec.get("git")
        packages.append(entry)
    packages.sort(key=lambda p: (p["name"] or ""))
    return {"schema": SCHEMA, "source": SOURCE, "packages": packages}


def dumps(index, generated):
    out = {
        "schema": index["schema"],
        "generated": generated,
        "source": index["source"],
        "packages": index["packages"],
    }
    return json.dumps(out, indent=2, ensure_ascii=False, sort_keys=False) + "\n"


def read_generated(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f).get("generated")
    except (OSError, ValueError):
        return None


# ------------------------------------------------------------------ main
def main(argv=None):
    default_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser(prog="registry.py", description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("validate", "build", "check"))
    ap.add_argument("--root", default=default_root)
    ap.add_argument("--packages", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--tags-cmd", default="git", choices=("git", "fixture"))
    ap.add_argument("--generated", default=None, help="force the timestamp (tests)")
    args = ap.parse_args(argv)

    packages_dir = args.packages or os.path.join(args.root, "packages")
    out = args.out or os.path.join(args.root, "index.json")
    records = load_records(packages_dir)
    extra = ("tags",) if args.tags_cmd == "fixture" else ()
    errors = validate_records(records, extra_allowed=extra)
    if errors:
        for rec in records:
            for e in rec.errors:
                print(e, file=sys.stderr)
        print(f"registry: {errors} error(s) in {len(records)} record(s)", file=sys.stderr)
        return 1

    if args.command == "validate":
        print(f"registry: {len(records)} package record(s) are valid")
        return 0

    import datetime

    generated = args.generated or read_generated(out)
    generated = generated or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    index = build_index(records, root=args.root, tags_source=args.tags_cmd)
    errors = 0
    for rec in records:
        for e in rec.errors:
            print(e, file=sys.stderr)
            errors += 1
    if errors:
        print(f"registry: {errors} error(s) while reading version tags", file=sys.stderr)
        return 1
    text = dumps(index, generated)
    if args.command == "check":
        try:
            with open(out, "r", encoding="utf-8") as f:
                current = f.read()
        except OSError:
            current = ""
        if current != text:
            print(f"registry: {out} is out of date; run 'python3 tools/registry.py build'", file=sys.stderr)
            return 1
        print(f"registry: {out} is up to date ({len(index['packages'])} package(s))")
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"registry: wrote {out} with {len(index['packages'])} package(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
