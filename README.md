# frt-packages

frt için **paket kataloğu ve paketler** — tek depo:

```
beyip/frt-packages
├── index.json            katalog (üretilir)
├── pkgs/<ad>/            paketlerin kaynağı
└── tools/registry.py     index.json'u üretir
```

## Kurulum

```sh
frt install tk          # katalogdan en yeni sürüm; frt.toml + frt.lock
frt install tk@1        # sürüm aralığı
frt install             # frt.toml'daki tüm bağımlılıklar (frt fetch ile aynı)
```

`frt install <ad>` paketi indirir, `frt.toml`'a yazar ve `frt.lock`'a commit'ini
sabitler:

```toml
[dependencies]
tk = { github = "beyip/frt-packages", tag = "tk-v1.1.0", subdir = "pkgs/tk" }
```

Aynı komutu tekrar çalıştırmak paketi günceller. Katalog
`https://raw.githubusercontent.com/beyip/frt-packages/main/index.json`
adresinden okunur (`FRT_INDEX` ile değiştirilir), altı saat
`FRT_CACHE/index.json`'da tutulur; `--offline` önbelleği kullanır.

## Paketler

| Paket | Ne | Sürüm | Platform |
|---|---|---|---|
| [`tk`](pkgs/tk) | tkinter benzeri GUI: pencere, başlık, etiket, düğme, metin girişi | 1.1.0 | Linux (X11/Xft), Windows (Win32/GDI) |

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
      "description": "tkinter benzeri GUI …",
      "license": "MIT",
      "latest": "1.1.0",
      "versions": [
        { "version": "1.1.0", "tag": "tk-v1.1.0", "commit": "…", "pre": false, "yanked": false }
      ]
    }
  ]
}
```

`repo` + `path` paketin yeri, `versions[].commit` `frt.lock`'un sabitlediği
commit. Şema: [`schema/index.schema.json`](schema/index.schema.json).

## Araç

```sh
python3 tools/registry.py validate   # kayıtları denetle
python3 tools/registry.py build      # index.json'u yeniden üret
python3 tools/registry.py check      # index.json güncel mi (CI)
```

Python 3.11+ ve `git`. Etiketler bu depodan okunur ([`tools/registry.py`](tools/registry.py)).
