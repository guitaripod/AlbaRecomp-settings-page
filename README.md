# AlbaRecomp: the options page in the game's own Settings look

The in-game options menu no longer draws a debug-font box: it draws FINAL FANTASY XIII-2's own Settings screen —
its font sheets (`wfnt18`, `wfnt28` from the HD GUI pack), its pointing-hand cursor, its row bands, the same
metrics as the real screen — with a themed icon for every option: a rounded tile in its section's colour (display
blue, graphics violet, audio green, controls amber, cutscenes cyan, boosters red) and a white glyph, drawn in the
engine's own code so it stays sharp at 4K. The rows, values and keys are unchanged: it is the launcher's Game
Options, live, still written back to `AlbaRecomp.cfg` for the launcher.

**And it opens where the game's own Settings screen does**: the pause menu (or the title's) → **Settings**, and the
options page takes that screen's place over it. Close it (`B` / Esc / a right-click outside the rows) and the game's
own Settings screen is what is left — its camera, subtitles, difficulty — natively navigable. `F1` still opens the
page over the live game (the picture dimmed behind it).

**Every option on one page**, no scrolling: the rows shrink to the count (28 design px at most, 12 at least, the
game's font with them). **And the mouse works**: it picks the row under the pointer, a left click changes it, a
right click back; the controller and the keyboard still do. The sheets are read at the first frame, so there is no
frame of the old box before the page.

![the page over the game's own Settings screen](docs/settings-page-settings-screen.png)

## The entry

The game's Settings screen is seen in the GUI manager: `[0x514de0c] + 0x9d0` is the Settings window's node while
that screen is up, and 0 at the title and in the Load screen (measured from memory dumps of all three). While it is
up the page opens in its place; closing the page leaves that screen behind, and only once it is closed does the next
Settings open the page again. While the page is up the controller is the page's (up/down/left/right/confirm/back)
and the game's screen behind gets a neutral one, with a short release lock after closing so the `B` that closed the
page does not also close the screen behind it.

## What it draws

Measured from the game's own Settings screen (1280x720 design):

| part | the game's |
|---|---|
| icons | a 30-icon set (`XRC_IC_*`), one per option, coloured by section, drawn as vector shapes (rounded tile + glyph) |
| title | `Settings` in `wfnt28`, the subtitle underlined |
| help bar | `HELP` and the current section, a rule under it |
| columns | `OPTION` left, `CURRENT SETTING` right, small capitals |
| rows | a light line at the top, a grey-to-black gradient on the left, black on the right, a slanted edge between them; white text with the game's hard shadow; the height from the number of rows (all of them fit) |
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
- `runtime/xrc_menu.h`: the page's rows (`XrcMenuPage`), `xrc_menu_page`, `xrc_menu_watch_settings`
- `runtime/xrc_menu.c`: the page built from the same `items[]` (section, label, value, pending, speed bar), the
  game's Settings screen's watcher
- `runtime/vk_d3d9.c`: the image, the upload once per change, the blend before the HDR pass, the box skipped when
  the page drew
- `runtime/hle_d3d9.c`: the watcher, once a frame
- `runtime/hle_dinput.c`: the controller's navigation of the page and the neutral one the game's screen gets
- `runtime/hle_user32.c`: the mouse taken away from the game's screen while the page is up (a click on a row picks
  and changes it)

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

- The page needs the HD GUI pack for the game's font and cursor; without it the box is drawn (and the game's
  Settings screen would need `XRC_MENU_STYLE=plain` to show at all — the page still takes its place).
- The signal is XIII-2's own: an update to the game that moves the GUI manager's fields would need it re-measured.
