# frt-packages

frt için **paket kataloğu ve paketlerin kendisi** — tek depo:

```
beyip/frt-packages
├── index.json            katalog (üretilir, elle düzenlenmez)
├── packages/<ad>.toml    paket kaydı (pull request ile)
├── pkgs/<ad>/            paketin kaynağı (frt.toml, src/, c/, tests/)
└── tools/registry.py     index.json'u üreten ve doğrulayan araç
```

Paketler ayrı depolarda değil, bu depoda `pkgs/<ad>/` altında durur; her sürüm
`<ad>-v<semver>` etiketiyle işaretlenir (`tk-v1.0.0`).

## Kurulum (kullanıcı tarafı)

```sh
frt install tk          # katalogdan en yeni sürüm; frt.toml + frt.lock
frt install tk@1.2      # sürüm aralığı
frt install             # frt.toml'daki tüm bağımlılıklar (frt fetch)
```

`frt.toml`'a yazılan satır:

```toml
[dependencies]
tk = { github = "beyip/frt-packages", subdir = "pkgs/tk", tag = "tk-v1.0.0" }
```

`frt install tk` komutunu tekrar çalıştırmak paketi **günceller** (satır yeni
etiketle yeniden yazılır). Katalog `FRT_INDEX` adresinden okunur
(varsayılan: `https://raw.githubusercontent.com/beyip/frt-packages/main/index.json`),
`FRT_CACHE/index.json`'da önbelleklenir, `--offline` önbelleği kullanır.

## Yayınlanan paketler

| Paket | Ne | Sürüm |
|---|---|---|
| [`tk`](pkgs/tk) | tkinter benzeri GUI (pencere, etiket, düğme, giriş; X11/Xft) | 1.0.0 |

## Yeni paket eklemek (yayıncı)

1. `pkgs/<ad>/` dizinini oluştur: `frt.toml` (`[package] name = "<ad>"`,
   `version = "1.0.0"`), `src/lib.frt`, gerekiyorsa `c/`, `tests/`, `README.md`,
   `LICENSE`.
2. Sürümü bu depoda etiketle: `git tag -a <ad>-v1.0.0 -m "<ad> 1.0.0"` ve
   `git push origin <ad>-v1.0.0`.
3. `packages/<ad>.toml` kaydını ekleyen bir PR aç:

   ```toml
   name = "tk"
   description = "tkinter benzeri GUI: pencere, etiket, düğme ve metin girişi"
   license = "MIT"
   keywords = ["gui", "tkinter"]
   official = true
   ```

4. CI doğrular; PR onaylanınca `index.json` otomatik üretilir.

Ayrıntılı kurallar: [CONTRIBUTING.md](CONTRIBUTING.md).

## index.json (schema 1)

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
      "latest": "1.0.0",
      "versions": [
        { "version": "1.0.0", "tag": "tk-v1.0.0", "commit": "…", "pre": false, "yanked": false }
      ],
      "keywords": ["gui", "tkinter"],
      "official": true
    }
  ]
}
```

- `repo` + `path`: paketin hangi deponun hangi dizininde olduğu.
- `versions`: her sürüm bir git etiketi; `commit` alanı `frt.lock`'un sabitlediği
  commit'tir (annotated etiketlerde peeled commit).
- `pre: true` ön sürüm, `latest` en yüksek kararlı sürüm.
- `yanked: true` geri çekilmiş sürüm; `frt install` onu seçmez.

Şema: [`schema/index.schema.json`](schema/index.schema.json).

## Geliştirme

```sh
python3 tools/registry.py validate        # packages/*.toml kuralları
python3 tools/registry.py build           # index.json'u yeniden üret
python3 tools/registry.py check           # index.json güncel mi (CI)
```

Python 3.11+ (tomllib) ve `git` gerekir. Etiketler bu depodan okunur
(`git ls-remote --tags .`), yani yeni sürüm için PR gerekmez.
