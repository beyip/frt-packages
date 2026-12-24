# frt-packages

frt için **paket kataloğu**. Bu depo yalnızca *dizin* tutar; paketlerin kendisi
kendi git depolarında yaşar.

- Katalog dosyası: [`index.json`](index.json) — elle düzenlenmez, üretilir.
- Paket kayıtları: `packages/<ad>.toml` — **pull request** ile eklenir.
- Üretici/doğrulayıcı: [`tools/registry.py`](tools/registry.py).

## Kurulum (kullanıcı tarafı)

```sh
frt install hello          # katalogdan 'hello' paketinin en yeni sürümünü ekler
frt install hello@1.2      # sürüm aralığı
frt install                # frt.toml'daki tüm bağımlılıkları indirir (frt fetch)
frt add beyip/frt-hello    # katalogu atlayıp doğrudan depodan ekler (bugün de çalışır)
```

`frt` katalogu `FRT_INDEX` adresinden okur (varsayılan:
`https://raw.githubusercontent.com/beyip/frt-packages/main/index.json`), bir kez
indirip önbelleğe alır (`FRT_CACHE/index.json`), `--offline` modunda önbellekten
kullanır.

## Paket ekleme (yayıncı tarafı)

1. Paket deponda `frt.toml` (`[package] name = "hello"`, `version = "1.0.0"`) olsun.
2. Sürümü bir git tag'i ile işaretle: `v1.0.0` (yeni sürümlerde `frt publish` bunu yapar).
3. Depoya GitHub **topic**'i ekle: `frt-package`.
4. Bu depoya `packages/hello.toml` dosyasını ekleyen bir PR aç:

   ```toml
   name = "hello"
   repo = "beyip/frt-hello"
   description = "Örnek frt paketi"
   license = "MIT"
   keywords = ["example"]
   official = true
   ```

5. CI doğrular; PR bir bakımcı tarafından onaylandığında `index.json` otomatik
   yeniden üretilir. Ayrıntılı kurallar: [CONTRIBUTING.md](CONTRIBUTING.md).

## Neden ayrı depo

Sürüm deposu (`beyip/frt`, derleyicinin `frt upgrade` ile baktığı yer) ile paket
kataloğu ayrı sorumluluklardır: sürüm deposu **ikili arşivler** barındırır,
bu depo **yalnızca metin** (kayıt + dizin) tutar. Katalog bozulsa bile kurulu
frt'ler ve `frt upgrade` etkilenmez.

## index.json biçimi (schema 1)

```json
{
  "schema": 1,
  "generated": "2026-12-24T00:00:00Z",
  "source": "frt-packages",
  "packages": [
    {
      "name": "hello",
      "repo": "beyip/frt-hello",
      "description": "Örnek frt paketi",
      "license": "MIT",
      "latest": "1.1.0",
      "versions": [
        { "version": "1.1.0", "tag": "v1.1.0", "commit": "06c801d…", "pre": false, "yanked": false }
      ],
      "keywords": ["example"],
      "official": true
    }
  ]
}
```

Kurallar:

- Sürümler **git tag**'lerinden türetilir; `commit` alanı o tag'in commit'idir
  (annotated tag'lerde peeled commit). `frt.lock` bu commit'i sabitler.
- `pre: true` = ön sürüm (`1.2.0-rc.1`). `latest` en yüksek **kararlı** sürümdür.
- `yanked: true` = geri çekilmiş sürüm; `frt install` onu seçmez.
- `git` alanı (opsiyonel) yalnızca **ayna** içindir; normalde yoktur ve
  `https://github.com/<repo>` kullanılır.

Şema dosyası: [`schema/index.schema.json`](schema/index.schema.json).

## Geliştirme

```sh
python3 tools/registry.py validate        # packages/*.toml kuralları
python3 tools/registry.py build           # index.json'u yeniden üret
python3 tools/registry.py check           # index.json güncel mi (CI)
```

Python 3.11+ (tomllib) ve `git` gerekir. `--tags-cmd fixture` ağ olmadan test
için kullanılır (`packages/*.toml` içine `tags = [{ tag, commit }]` eklenir).
