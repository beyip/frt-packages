# Katkı kuralları

Bu depoya yalnızca **katalog kayıtları** eklenir. Paket kodu buraya girmez.

## PR kuralları

1. **Tek PR = tek paket.** Dosya adı `packages/<ad>.toml`, içindeki `name`
   dosya adıyla aynı olmalı.
2. Paket deposu **herkese açık** ve içinde `frt.toml` bulunmalı.
3. Depoda en az bir **`vX.Y.Z`** biçiminde semver tag olmalı (`v` opsiyonel).
   Tag'siz depo katalogda sürümsüz görünür ve CI uyarı verir.
4. Depoya `frt-package` **topic**'i eklenmiş olmalı (eski `frt search` yolu ve
   keşif için).
5. `license` zorunlu ve gerçek bir SPDX kimliği olmalı (`MIT`, `Apache-2.0`, …).
   `NOASSERTION` kabul edilmez.
6. `description` en fazla 200 karakter, kısa ve Türkçe/İngilizce tek cümle.
7. İsimler: `^[a-z][a-z0-9_-]{1,49}$`. `std`, `frt`, `core` ayrılmıştır.
   İsim **global olarak tekildir**; çakışmada ilk yayınlayan kazanır ve itiraz
   için bu depoda issue açılır.
8. Paket, adını hak etmeli: başka bir paketin ismini/`use` yolunu taklit eden,
   boş veya `frt.toml`'suz depolar reddedilir.
9. Bakımcı *resmî* paketleri `official = true` ile işaretler; katkı PR'ları bunu
   kendiliğinden ekleyemez.

## Alanlar

| Alan | Zorunlu | Not |
|---|---|---|
| `name` | ✔ | dosya adıyla aynı, tekil |
| `repo` | ✔ | `user/repository` |
| `description` | ✔ | ≤ 200 karakter |
| `license` | ✔ | SPDX kimliği |
| `keywords` | – | en fazla 10 |
| `homepage` | – | belge/website adresi |
| `official` | – | yalnızca bakımcı |
| `git` | – | yalnızca ayna (ayna URL'i) |
| `yanked` | – | geri çekilen sürümler: `["1.0.1"]` |

Örnek:

```toml
name = "regex"
repo = "beyip/frt-regex"
description = "Regular expressions for frt"
license = "MIT"
keywords = ["regex", "text"]
homepage = "https://github.com/beyip/frt-regex"
```

## Sürüm yayınlama

Paket deposunda:

```sh
frt publish            # frt.toml'daki sürümü tag'ler ve push eder
```

Yeni tag bu depoya **PR açmadan** yansır: `index.json` günlük olarak (ve her
`workflow_dispatch`'ta) yeniden üretilir, tag'ler `git ls-remote` ile okunur.
Yani sürüm çıkarmak için buraya PR gerekmez; buraya PR yalnızca **yeni paket**
veya **meta veri değişikliği** (açıklama, lisans, `yanked`) içindir.

Bir sürümü geri çekmek: `yanked = ["1.2.0"]` satırını ekleyen PR.

## CI ne yapar

- `pull_request`: `tools/registry.py validate` + `build` (kuru çalışma) —
  kayıt geçerli mi, tag'ler okunabiliyor mu, isim çakışması var mı.
- `push` (main) / `schedule` / `workflow_dispatch`: `index.json` yeniden
  üretilir ve değiştiyse commit edilir.
