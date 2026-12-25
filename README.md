# frt-packages

The **package catalog and package sources** for [frt](https://github.com/beyip/frt) — one repository:

```
beyip/frt-packages
├── index.json            the catalog (generated)
├── pkgs/<name>/          package sources
└── tools/registry.py     builds index.json
```

## Install

```sh
frt install tk          # newest version from the catalog; writes frt.toml + frt.lock
frt install tk@1        # version range
frt install             # every dependency in frt.toml (same as frt fetch)
```

`frt install <name>` downloads the package, adds it to `frt.toml` and pins its
commit in `frt.lock`:

```toml
[dependencies]
tk = { github = "beyip/frt-packages", tag = "tk-v1.1.0", subdir = "pkgs/tk" }
```

Running the same command again updates the package. The catalog is read from
`https://raw.githubusercontent.com/beyip/frt-packages/main/index.json`
(override with `FRT_INDEX`) and kept in `FRT_CACHE/index.json` for six hours;
`--offline` uses the cached copy.

Sources are fetched with `git fetch --depth 1` from
`https://github.com/beyip/frt-packages` at the **exact commit in `frt.lock`**,
then stored in `FRT_CACHE/git/github.com_beyip_frt-packages-<slug>/<commit>/`
with a `sha256` next to it. Nothing is installed system-wide; a package lives
inside the project that asked for it.

## Packages

| Package | What | Version | Platform |
|---|---|---|---|
| [`tk`](pkgs/tk) | tkinter-like GUI: window, heading, label, button, text entry | 1.1.0 | Linux (X11/Xft), Windows (Win32/GDI) |

## index.json

```json
{
  "schema": 1,
  "generated": "2026-12-24T00:00:00Z",
  "source": "frt-packages",
  "packages": [
    {
      "name": "tk",
      "repo": "beyip/frt-packages",
      "path": "pkgs/tk",
      "description": "tkinter-like GUI …",
      "license": "MIT",
      "latest": "1.1.0",
      "versions": [
        { "version": "1.1.0", "tag": "tk-v1.1.0", "commit": "…", "pre": false, "yanked": false }
      ]
    }
  ]
}
```

`repo` + `path` locate the package; `versions[].commit` is what `frt.lock`
pins. Schema: [`schema/index.schema.json`](schema/index.schema.json).

## Tooling

```sh
python3 tools/registry.py validate   # check the records
python3 tools/registry.py build      # regenerate index.json
python3 tools/registry.py check      # is index.json up to date (CI)
```

Python 3.11+ and `git`. Tags are read from this repository
([`tools/registry.py`](tools/registry.py)).
