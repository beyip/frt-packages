# Katkı kuralları

Bu depo hem kataloğu (`index.json`, `packages/`) hem de paketlerin kaynağını
(`pkgs/`) tutar. Yeni bir **depo açılmaz**.

## PR kuralları

1. **Tek PR = tek paket.** İki dosya: `pkgs/<ad>/` dizini ve
   `packages/<ad>.toml` kaydı.
2. `pkgs/<ad>/frt.toml` içinde `[package] name = "<ad>"` ve bir `version`
   olmalı; `name` kayıt dosyasının adıyla aynı olmalı.
3. Sürüm etiketi bu depoda atılır: **`<ad>-vX.Y.Z`** (`tk-v1.0.0`). Etiket
   sürüm numarasıyla aynı olmalı; `frt publish` bu depoda kullanılmaz, etiket
   elle atılır (`git tag -a tk-v1.0.0 -m "tk 1.0.0"`).
4. Paket, ayrı bir GitHub deposu **değildir**; kodu `pkgs/<ad>/` altında gelir.
   Dış bir depoda yaşayan paketler için kayıtta `repo` alanı verilebilir
   (istisna; tercih edilen yol bu depodur).
5. `license` zorunlu ve gerçek bir SPDX kimliği olmalı (`MIT`, `Apache-2.0`, …).
6. `description` en fazla 200 karakter, tek cümle.
7. İsimler: `^[a-z][a-z0-9_-]{1,49}$`. `std`, `frt`, `core` ayrılmıştır.
   İsim **global olarak tekildir**; çakışmada ilk yayınlayan kazanır.
8. `official = true` yalnızca bakımcılar tarafından eklenir.
9. Paket `frt test` ile testlerini getirmeli (`pkgs/<ad>/tests/`), README ve
   LICENSE içermeli.

## Kayıt alanları (`packages/<ad>.toml`)

| Alan | Zorunlu | Not |
|---|---|---|
| `name` | ✔ | dosya adıyla aynı, tekil |
| `description` | ✔ | ≤ 200 karakter |
| `license` | ✔ | SPDX kimliği |
| `keywords` | – | en fazla 10 |
| `homepage` | – | belge adresi |
| `official` | – | yalnızca bakımcı |
| `repo` | – | varsayılan: bu depo (`beyip/frt-packages`) |
| `path` | – | varsayılan: `pkgs/<ad>` |
| `git` | – | yalnızca ayna |
| `yanked` | – | geri çekilen sürümler: `["1.0.1"]` |

## Sürüm yayınlama

```sh
# pkgs/<ad>/frt.toml içindeki version ile aynı olacak
git tag -a <ad>-v1.2.0 -m "<ad> 1.2.0"
git push origin <ad>-v1.2.0
```

Etiket yeni sürümü katalogda **PR'sız** görünür kılar: `index.json` her gün ve
her `workflow_dispatch`'ta yeniden üretilir. PR yalnızca **yeni paket** veya
**meta veri değişikliği** (açıklama, lisans, `yanked`) içindir.

Bir sürümü geri çekmek: kayda `yanked = ["1.2.0"]` ekleyen PR.

## CI ne yapar

- `pull_request`: `tools/registry.py validate` + `build` (kuru çalışma).
- `push` (main) / `schedule` / `workflow_dispatch`: `index.json` yeniden
  üretilir, değiştiyse commit edilir.
