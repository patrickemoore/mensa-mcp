# Hero image

`docs/hero.png` (2560 x 1280, the 1280 x 640 social-preview size at 2x) shows a real
`find_meal` answer: `docs/hero.py` runs the server in memory against the recorded menus in
`tests/fixtures/` and lays out the first five hits with `docs/hero.css`.

To redo it after the fixtures or the tools change:

```sh
uv run --with playwright python docs/hero.py
```

Playwright needs a Chromium: run `uv run --with playwright playwright install chromium` once,
or point `CHROMIUM` at an existing browser binary. Check it at full size and as a 320 px
thumbnail, then set it as the repository's social preview (Settings, Social preview).
