# frt-tk

[frt](https://github.com/beyip/frt) için **tkinter benzeri** küçük bir GUI paketi:
pencere, başlık, etiket, düğme ve metin girişi. Linux/BSD'de X11 + Xft,
Windows'ta Win32 + GDI üzerinde çalışır; Türkçe karakterler dahil UTF-8 çizer.

![örnek](docs/screenshot.png)

```frt
use tk

fn main():
    var w := tk.window("Sayaç", 480, 340)
    if not w.open():
        return
    sayi := w.label("0")
    artir := w.button("+ 1")

    var n := 0
    while w.open():
        ev := w.next()                 # çiz, olay bekle
        if ev.kind == tk.CLOSE:
            stop
        if ev.kind == tk.CLICK and ev.id == artir:
            n += 1
            w.set_text(sayi, "{n}")
    w.close()
```

## Kurulum

```sh
frt install tk                 # katalogdan (beyip/frt-packages, pkgs/tk)
```

`frt.toml`'a yazılan satır:

```toml
[dependencies]
tk = { github = "beyip/frt-packages", tag = "tk-v1.1.0", subdir = "pkgs/tk" }
```

Paket ayrı bir depoda değil, [beyip/frt-packages](https://github.com/beyip/frt-packages)
içinde `pkgs/tk` altında durur; her sürüm `tk-vX.Y.Z` etiketiyle işaretlenir.
`frt install tk` komutunu yeniden çalıştırmak paketi günceller.

Katalogdan kurulmuş hâli:

![katalogdan](docs/from-catalog.png)

### Gereksinimler

| Platform | Ne gerekir |
|---|---|
| Linux / BSD | X11 + Xft geliştirme dosyaları (Debian/Ubuntu: `libx11-dev libxft-dev libfontconfig1-dev`, Fedora: `libX11-devel libXft-devel fontconfig-devel`) |
| Windows | Ek bir şey gerekmez; `frt` Windows sürümü MinGW-w64 (`gcc`) ile gelir, pencere ve çizim `gdi32`/`user32` ile yapılır |
| macOS | XQuartz kuruluysa Linux ile aynı yol |

Projenin `frt.toml` dosyasına **`[build] static = false`** satırını ekleyin.
Statik bağlamada libXft/libfreetype `.a` dosyaları çekilir ve `-lbz2`, `-lxcb`
gibi aktarım bağımlılıkları eksik kalır (Windows'ta statik bağlama zaten
kullanılmaz, satır orada zarar vermez):

```toml
[build]
static = false

[dependencies]
tk = { github = "beyip/frt-packages", tag = "tk-v1.1.0", subdir = "pkgs/tk" }
```

Paketin kendi `[build]` bölümü platforma göre ayrılır; bu yüzden aynı `frt.toml`
hem Linux'ta hem Windows'ta derlenir:

```toml
[build]
csources = ["c/tk.c"]
pkg.linux = ["xft", "x11", "fontconfig"]
libs.windows = ["gdi32", "user32"]
static = false
```

## tkinter ile karşılıkları

| tkinter | frt-tk |
|---|---|
| `tkinter.Tk()` | `tk.window(başlık, genişlik, yükseklik)` |
| `tk.Label` | `w.label(metin)` |
| `tk.Button` | `w.button(metin)` |
| `tk.Entry` | `w.entry(başlangıç_metni)` |
| `command=fonksiyon` | `ev := w.next()` döngüsünde `ev.id` karşılaştırması |
| `mainloop()` | `while w.open(): ev := w.next()` |
| `widget.config(text=...)` | `w.set_text(tutamak, metin)` |
| `widget.get()` | `w.text(tutamak)` |

frt'de iç içe fonksiyon (closure) yok; bu yüzden tkinter'deki `command=` yerine
olay döngüsü var. Aynı sonucu verir, yalnızca `if` ile dallandırılır.

## Pencere

| Çağrı | Ne yapar |
|---|---|
| `tk.window(baslik, w, h)` | 11 punto ile pencere; `open()` başarıyı söyler |
| `tk.window_size(baslik, w, h, punto)` | aynısı, başka yazı boyutu |
| `w.open()` | pencere hâlâ açık mı |
| `w.next()` | çizer, olayı bekler (sonsuz) ve `Event` döndürür |
| `w.poll(ms)` | aynısı, en fazla `ms` milisaniye bekler (oyun/animasyon döngüsü) |
| `w.close()` | pencereyi ve X bağlantısını kapatır |

## Bileşenler

| Çağrı | Döndürdüğü tutamak |
|---|---|
| `w.heading(metin)` | başlık satırı (turuncu alt çizgi) |
| `w.label(metin)` | etiket |
| `w.button(metin)` | düğme |
| `w.entry(baslangic)` | metin girişi (tıklayınca odaklanır, yazı yazılır, BackSpace çalışır) |
| `w.set_text(tutamak, metin)` | metni değiştirir |
| `w.text(tutamak)` | metni okur |
| `w.focus_on(tutamak)` | odağı bir girişe verir |

Yerleşim dikey (**pack**): bileşenler yukarıdan aşağıya, pencerenin genişliğini
kullanarak dizilir. Pencere yeniden boyutlandırılırsa yeniden hesaplanır.

## Olaylar

`w.next()` / `w.poll()` bir `Event` döndürür:

| Alan | Anlamı |
|---|---|
| `ev.kind` | `tk.CLICK`, `tk.KEY`, `tk.CLOSE`, `tk.RESIZE`, `tk.NONE` |
| `ev.id` | tıklanan bileşenin tutamacı; klavyede odaktaki bileşen (-1: yok) |
| `ev.text` | yazılan UTF-8 metin (`tk.KEY`) |
| `ev.key` | özel tuş: `tk.KEY_ENTER`, `KEY_BACKSPACE`, `KEY_TAB`, `KEY_ESCAPE`, `KEY_LEFT`, `KEY_RIGHT`, `KEY_UP`, `KEY_DOWN`, `KEY_HOME`, `KEY_END`, `KEY_DELETE` (0: normal metin) |

Giriş alanına yazılan metin paketin içinde tutulur: `ev.text` her zaman son
yazılan parçadır, alanın tamamı için `w.text(tutamak)` kullanın.

## Testler

```sh
frt test            # 5 test: UTF-8 geri silme, palet, ekransız pencere
frt run             # bu depodaki örnek: examples/sayac
```

Örnek, ekranı olmayan makinelerde de açılabilir:

```sh
xvfb-run -a frt run examples/sayac/src/main.frt
```

## Sınırlar

- Linux/BSD: **X11** (Wayland'de XWayland ile çalışır). Windows: **Win32 + GDI**
  (Windows 7 ve üzeri). macOS yalnızca XQuartz ile.
- Tek pencere, dikey yerleşim; kaydırma, menü, çok satırlı metin, resim yok.
- Linux'ta yazı tipi DejaVu Sans (yoksa `sans-*`), Windows'ta Segoe UI;
  11 punto varsayılan, Windows'ta DPI ölçeği dikkate alınır.
- Paket, derleyicinin platforma göre ayrılan `[build]` alanlarını kullanır
  (`pkg.linux`, `libs.windows`).

## Lisans

MIT — bkz. [LICENSE](LICENSE).
