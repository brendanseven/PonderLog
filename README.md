# PonderLog

A lightweight, offline daily journal: to-dos, schedule, notes and reflection.

![PonderLog in the Neon Night theme](screenshots/neon.png)

- One page per day. Unfinished to-dos carry over to today.
- Everything saves as you type.
- Four themes, picked from the ⚙ menu:

| Space Odyssey | Sketchpad | Coffee |
|---|---|---|
| ![Space Odyssey theme](screenshots/space.png) | ![Sketchpad theme](screenshots/sketch.png) | ![Coffee theme](screenshots/coffee.png) |

## Get started (Mac)

Click **Code → Download ZIP** above and unzip it, or clone the repo. Then open Terminal in that folder.

### In your browser

You need Python 3.9 or newer (`xcode-select --install` includes it) and an up-to-date browser.

```sh
python3 ponderlog.py
```

PonderLog opens at http://127.0.0.1:8765. Press Ctrl+C in Terminal to stop it.

### As a Mac app

You need an Apple Silicon Mac and [Homebrew](https://brew.sh).

```sh
brew install python@3.15
./make-app.sh
open PonderLog.app
```

Building needs internet once, to download [pywebview](https://pywebview.flowrl.com). Keep the folder where it is, because the app runs from it. If you move it, run `./make-app.sh` again.

Use the app or the browser, not both at once: the last one to save a day wins.

## Your journal

Entries are saved in the `PonderLog` folder in your home folder, one JSON file per day. Nothing leaves your Mac. The files are **not encrypted**, so anyone who can open your account's files can read them. To back up your journal, copy that folder.

To keep it somewhere else when running in the browser, set `PONDERLOG_DATA`:

```sh
PONDERLOG_DATA=~/some/folder python3 ponderlog.py
```

## How it works

- `ponderlog.py`: a small web server using only Python's standard library. It accepts connections only from your own computer.
- `index.html`: the whole interface, with no build step.
- `app.py`, `launcher.c`, `make-app.sh`, `icon.icns`: the Mac app window, its build and its icon.

Run the tests with `python3 -m unittest test_ponderlog`.

## Contributing

Bug reports are welcome. This is a small personal project, so please open an issue before sending code.

## Roadmap

- Windows support (coming soon)
- Downloadable apps, with no terminal needed

## License

[MIT](LICENSE)
