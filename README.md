# Her Tired Eyes

A calm VS Code theme tuned for Zig. Plain code stays quiet grey; color goes to the
things that carry meaning, and punctuation fades into the background.

| Role | Light | Dark | What it covers |
|---|---|---|---|
| code | `#464341` | `#eff2f6` | variables, params, fields, namespaces |
| keyword | `#0053cb` | `#2cc8ff` | `pub fn`, `const`, `var`, `comptime`, `and`, `or` |
| flow | `#b40d1f` | `#ff525b` | `if else switch while for try catch return break defer`, every function name (bold where defined), `@builtins`, error names, `unreachable`, `@panic` |
| type | `#ce7006` | `#ffbd07` | types, enum members, `struct`/`enum`/`union`, all literals |
| punct | `#888784` | `#8b9198` | punctuation, operators, brackets |
| chain | `#0053cb` | `#2cc8ff` | last link of a member chain: `opts.authorized_root.[bytes]`, `std.crypto.[sign].Ed25519` |
| doc | `#79726d` | `#a6adb5` | `///` doc comments, italic |
| comment | `#a19a96` | `#798189` | `//` comments, italic |

Other languages get the same roles through general rules (keywords blue, control flow and
functions red, types and values warm, punctuation grey). The light interface uses one flat
background with thin borders; the dark one is layered like GitHub Dark, two steps lighter
(editor `#2e3339`, side bar, panel and popups `#292e33`). The keyword blue is the accent.

## How it works

- `palettes/*.json` hold the colors, one file per variant: `ui` for the workbench,
  `syntax` for code.
- `build.py` turns each palette into a theme through one shared layout, so light and dark
  color exactly the same things.
- `syntaxes/zig.injection.json` adds Zig scopes the stock grammar lacks: PascalCase types
  (but `Name(` stays a function call), error-set names, `unreachable`/`@panic` as flow,
  the last link of member chains, function declarations.
- Types are colored by the grammar on purpose, not by ZLS: ZLS labels a call like
  `KeyHashMap(u8)` the same as `u8`. For the same reason the general rules avoid broad
  scopes like `entity.name.type` and `support.type`, which VS Code falls back to for
  semantic tokens.

## Build and install

```sh
python3 build.py            # regenerate themes/
python3 build.py --install  # regenerate, pack dist/*.vsix, install into Code - OSS
```

Then run **Developer: Reload Window** and pick **Her Tired Eyes Light** or **Her Tired Eyes Dark**.

## Status

- Light: tuned by eye, in daily use.
- Dark: same roles and hues adapted for a dark background, with near-white code and accents
  pushed to full saturation for Monokai-level pop.
