# AlbaRecomp: the options page in the game's own Settings look

The in-game options menu (F1) no longer draws a debug-font box: it draws FINAL FANTASY XIII-2's own Settings
screen — its font sheets (`wfnt18`, `wfnt28` from the HD GUI pack), its pointing-hand cursor, its row bands, the
dimmed picture behind, the same metrics as the real screen. The rows, values and keys are unchanged: it is the
launcher's Game Options, live, still written back to `AlbaRecomp.cfg` for the launcher.

![the page at 3840x2160, shown at 1280x720](docs/settings-page-4k.png)

## What it draws

Measured from the game's own Settings screen (1280x720 design):

| part | the game's |
|---|---|
| title | `Settings` in `wfnt28`, the subtitle underlined |
| help bar | `HELP` and the current section, a rule under it |
| columns | `OPTION` left, `CURRENT SETTING` right, small capitals |
| rows | 28 px pitch: a 2 px light line, a grey-to-black gradient on the left, black on the right, a slanted edge between them; white text with the game's hard shadow |
| selected | the pointing hand (`cursor001`), the row a shade brighter |
| sections | a thin rule with the section's name |
| footer | the key hints, in the game's footer position |

The sheets are the player's own (`XRC_HD_DIR/hd_textures/gui_resident`); only their ASCII glyph rectangles and
advances are in the source (`xrc_theme_glyphs.h`), measured from the sheets. Nothing of the game ships here.

The page is painted into the back buffer **before** the HDR pass, as the game's own UI is, so SDR and HDR treat it
alike; it is painted once per change and blended (premultiplied alpha) by `blit_draw`. Without the HD sheets the
old box is drawn, one log line says why; `XRC_MENU_STYLE=plain` forces it.

## Files

The runtime lives in the launcher's `bundle.bin`, not in this repository. `patches/0001-settings-page.patch` applies
to the bundle's source tree (`runtime/...`) with `patch -p1`:

- new: `runtime/xrc_theme.c`, `runtime/xrc_theme.h`, `runtime/xrc_theme_glyphs.h`
- `runtime/xrc_menu.h`: the page's rows (`XrcMenuPage`) and `xrc_menu_page`
- `runtime/xrc_menu.c`: the page built from the same `items[]` (section, label, value, pending, speed bar)
- `runtime/vk_d3d9.c`: the image, the upload once per change, the blend before the HDR pass, the box skipped when
  the page drew

## Build and test

Fetched and built like any other change to the bundle; the local loop used the launcher's own flags from
`obj/runtime.stamp` (plus `-DXRC_TEST_ESCAPE` for a test build) and the objects in `obj/`:

```
clang -m64 -O1 -w -march=native -flto=thin -DXRC_FRAME_LIMIT=60 ... -DXRC_NO_TOOLS -c runtime/xrc_theme.c -o obj/rt_xrc_theme.o
clang -Wl,-S -no-pie -flto=thin -O1 -o AlbaRecomp-test @link.rsp ... libav*.a -l:libssl.so.3 -l:libcrypto.so.3 -pthread -lm -ldl
```

Checked (tools build, `XRC_VK_HEADLESS=1`, `XRC_SHOT`, 720p and 3840x2160): F1 opens it; Up/Down move, Left/Right
change (STRETCH TO FILL written to the `.cfg` and `XRC_MENU_KEYS`); Esc/F1 close; the page scales at 4K; the game's frame limiter and the HDR pass are unaffected. (`XRC_MENU_STYLE=plain`
returns the old box, which draws into the swap chain image after the HDR pass, as before -- not into a headless
`XRC_SHOT`.)

## Still open

- The entry is still the F1 key. Opening it from the game's own pause menu needs the menu's scene/selection
  intercepted (XIII-2's menus are Bonsai script, not a C table the way FFXIII's are).
- The page needs the HD GUI pack for the game's font and cursor; without it the box is drawn.
