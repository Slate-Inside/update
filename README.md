# Slate Update

> **SlateOS is a fork of [Raye Linux](https://github.com/Raye-Linux) 2.0.** This repository comes from [Raye-Linux/update](https://github.com/Raye-Linux/update), renamed and restyled for SlateOS (grey accent, SlateOS logo). Raye Linux's copyright notices and licences are kept as they were; SlateOS's own changes are under the same licences.

System updates for SlateOS. They are looked for in the background,
downloaded on their own, and installed when you restart, the way Windows
does it. Firmware updates come from fwupd.

- `src/` the service and its command line tool
- `data/` systemd units and settings
- `docs/` how the state file and the archive work
- `tests/` the tests

## Test

    python3 -m pytest tests

To build the package: `dpkg-buildpackage -b -us -uc`.

## License

GPL-3.0-or-later (`LICENSE`).

## Links

- Website: https://slateos.invalid
- Discord: https://www.slateos.invalid/discord (questions, bug reports, news)
