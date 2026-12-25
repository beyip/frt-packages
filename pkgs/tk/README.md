# frt-tk

A small **tkinter-like** GUI package for [frt](https://github.com/beyip/frt):
window, heading, label, button and text entry. It runs on X11 + Xft on
Linux/BSD and on Win32 + GDI on Windows, and draws UTF-8 (Turkish characters
included).

![example](docs/screenshot.png)

```frt
use tk

fn main():
    var w := tk.window("Counter", 480, 340)
    if not w.open():
        return
    count_label := w.label("0")
    inc := w.button("+ 1")

    var n := 0
    while w.open():
        ev := w.next()                 # draw, wait for an event
        if ev.kind == tk.CLOSE:
            stop
        if ev.kind == tk.CLICK and ev.id == inc:
            n += 1
            w.set_text(count_label, "{n}")
    w.close()
```

## Install

```sh
frt install tk                 # from the catalog (beyip/frt-packages, pkgs/tk)
```

The line written into `frt.toml`:

```toml
[dependencies]
tk = { github = "beyip/frt-packages", tag = "tk-v1.1.0", subdir = "pkgs/tk" }
```

The package does not live in a separate repository; it sits under `pkgs/tk`
inside [beyip/frt-packages](https://github.com/beyip/frt-packages) and every
release is marked with a `tk-vX.Y.Z` tag. Running `frt install tk` again
updates the package.

Installed from the catalog:

![from the catalog](docs/from-catalog.png)

### Requirements

| Platform | What is needed |
|---|---|
| Linux / BSD | X11 + Xft development files (Debian/Ubuntu: `libx11-dev libxft-dev libfontconfig1-dev`, Fedora: `libX11-devel libXft-devel fontconfig-devel`) |
| Windows | Nothing extra; the Windows build of `frt` ships MinGW-w64 (`gcc`) and the window/drawing go through `gdi32`/`user32` |
| macOS | Same path as Linux when XQuartz is installed |

Add **`[build] static = false`** to the project's `frt.toml`. Static linking
pulls the libXft/libfreetype `.a` files and then fails on transitive
dependencies such as `-lbz2` and `-lxcb` (static linking is not used on
Windows anyway, the line is harmless there):

```toml
[build]
static = false

[dependencies]
tk = { github = "beyip/frt-packages", tag = "tk-v1.1.0", subdir = "pkgs/tk" }
```

The package's own `[build]` section is split per platform, so the same
`frt.toml` compiles on both Linux and Windows:

```toml
[build]
csources = ["c/tk.c"]
pkg.linux = ["xft", "x11", "fontconfig"]
libs.windows = ["gdi32", "user32"]
static = false
```

## tkinter equivalents

| tkinter | frt-tk |
|---|---|
| `tkinter.Tk()` | `tk.window(title, width, height)` |
| `tk.Label` | `w.label(text)` |
| `tk.Button` | `w.button(text)` |
| `tk.Entry` | `w.entry(initial_text)` |
| `command=function` | compare `ev.id` inside the `ev := w.next()` loop |
| `mainloop()` | `while w.open(): ev := w.next()` |
| `widget.config(text=...)` | `w.set_text(handle, text)` |
| `widget.get()` | `w.text(handle)` |

frt has no nested functions (closures), so instead of tkinter's `command=`
there is an event loop. Same result, just branched with `if`.

## Window

| Call | What it does |
|---|---|
| `tk.window(title, w, h)` | window at 11 pt; `open()` reports success |
| `tk.window_size(title, w, h, pt)` | same, with another font size |
| `w.open()` | is the window still open |
| `w.next()` | draws, waits for an event (forever) and returns an `Event` |
| `w.poll(ms)` | same, waits at most `ms` milliseconds (game/animation loop) |
| `w.close()` | closes the window and the display connection |

## Widgets

| Call | Handle it returns |
|---|---|
| `w.heading(text)` | heading line (orange underline) |
| `w.label(text)` | label |
| `w.button(text)` | button |
| `w.entry(initial)` | text entry (click to focus, type, BackSpace works) |
| `w.set_text(handle, text)` | changes the text |
| `w.text(handle)` | reads the text |
| `w.focus_on(handle)` | moves the focus to an entry |

Layout is vertical (**pack**): widgets are stacked top to bottom using the
window width. They are laid out again when the window is resized.

## Events

`w.next()` / `w.poll()` return an `Event`:

| Field | Meaning |
|---|---|
| `ev.kind` | `tk.CLICK`, `tk.KEY`, `tk.CLOSE`, `tk.RESIZE`, `tk.NONE` |
| `ev.id` | handle of the clicked widget; for keys, the focused widget (-1: none) |
| `ev.text` | typed UTF-8 text (`tk.KEY`) |
| `ev.key` | special key: `tk.KEY_ENTER`, `KEY_BACKSPACE`, `KEY_TAB`, `KEY_ESCAPE`, `KEY_LEFT`, `KEY_RIGHT`, `KEY_UP`, `KEY_DOWN`, `KEY_HOME`, `KEY_END`, `KEY_DELETE` (0: ordinary text) |

Text typed into an entry is kept inside the package: `ev.text` is always the
last typed fragment, use `w.text(handle)` for the whole field.

## Tests

```sh
frt test            # 5 tests: UTF-8 backspace, palette, window without a display
frt run             # the example in this repo: examples/sayac
```

The example also opens on machines without a display:

```sh
xvfb-run -a frt run examples/sayac/src/main.frt
```

## Limits

- Linux/BSD: **X11** (works under XWayland on Wayland). Windows: **Win32 + GDI**
  (Windows 7 and later). macOS only through XQuartz.
- A single window, vertical layout; no scrolling, menus, multi-line text or images.
- Fonts: DejaVu Sans on Linux (falling back to `sans-*`), Segoe UI on Windows;
  11 pt by default, the DPI scale is taken into account on Windows.
- The package uses the compiler's per-platform `[build]` keys
  (`pkg.linux`, `libs.windows`).

## License

MIT — see [LICENSE](LICENSE).
