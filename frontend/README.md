# HealthCode — Neural Frontier design source

The design source for [HealthCode Analysis](../README.md): Jinja templates, CSS, browser ES modules and JSON data. Graphite, mint and copper; a generated neural illustration and scroll-controlled eight-second film; locally served fonts and browser-only tools.

`python scripts/build_frontend.py` builds it into a local static preview, and `python wordpress-native/scripts/build_native.py` converts it into the native Elementor Free layouts and the `healthcode-native` plugin that serve the live site ([wordpress-native/README.md](../wordpress-native/README.md)). The validation history in [VALIDATION.md](VALIDATION.md) describes the local preview at that date, not the current public serving stack.

The imported library articles in `data/library.json` are awaiting editorial verification and are excluded from search indexing until verified. The tools are educational tools, not clinically validated.

## Preview

From the project root, using Python with the root requirements installed:

```sh
python scripts/build_frontend.py
python scripts/preview_frontend.py
```

The server prints its local URL. Host and port are configured in `frontend/site.config.json`. The generated `frontend-preview/` directory is ignored by Git. No cloud deployment command is part of this workflow.

## Source ownership

- `data/library.json`: normalized imported editorial content, original IDs, and routes. Refresh explicitly with `python scripts/import_frontend_content.py` when a new WordPress export is ready.
- `data/site.json`: publication identity, navigation, curated selections, and interface copy.
- `data/tools.json`: tool definitions, educational coefficients, source references, validation messages, and maintained usage guides. Imported tool articles remain in the normalized source; current tool pages display instructions matching their implemented behavior.
- `site.config.json` and `scripts/frontend_settings.py`: build paths, local server settings, limits, and typed configuration loading. The browser makes no paid API calls. Offline media production uses `media.config.json` and a private `OPENROUTER_API_KEY` documented in `.env.example`.
- `templates/`: page structures and presentation copy. Jinja autoescaping remains enabled for imported content.
- `styles/`: visual design and motion. `frontier.css` supplies the current visual system over the retained base styles; homepage-only `hero.css` owns the refined hero composition.
- `scripts/`: search, reading list, dialog/menu behavior, local tools (`calculations.mjs`), bounded motion (`frontier.mjs`) and the "Ask the library" site guide (`assistant.mjs`). The guide is deterministic and runs in the browser; its policy and patterns are in `site.config.json` → `client.assistant`, its wording in `data/site.json`. The optional "Ask AI" answers are served by the native plugin, not by this directory.
- `artwork/`: Blender draft-composition source and the revision brief. The final image/video were generated through the approved paid pilot; raw media stays ignored. Fonts and their open-source licenses are in `assets/fonts/`.

The build manifest removes obsolete generated files on subsequent builds and preserves unmanaged files. Keep manual changes in source files instead of editing generated HTML.

## Checks

```sh
python -m unittest discover -s tests -p test_frontend.py
node --test "frontend/tests/*.test.mjs"   # calculations, site guide and held-out floors
node --check frontend/scripts/app.mjs
```

`bash scripts/run-all-tests.sh` runs these together with every other offline suite. Changing the site guide's patterns requires re-running the evaluation and writing a new held-out set ([tests/README.md](../tests/README.md)).

See `VALIDATION.md` for the recorded local verification and its limits.

## Related documentation

- [Design notes](DESIGN.md) (tokens in `styles/tokens.css`) · [Validation](VALIDATION.md) · [Revision brief](artwork/REVISION-BRIEF.md)
- [Architecture](../docs/ARCHITECTURE.md): how this design source relates to the live native build
- [Accessibility statement](../docs/legal/ACCESSIBILITY.md) · [AI transparency](../docs/legal/AI-TRANSPARENCY.md)
- Font licences: [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md)
