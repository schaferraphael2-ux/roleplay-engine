# Tests

    pip install playwright        # plus Chrome or `playwright install chromium`
    python3 engine_test.py        # the engine with a mocked model
    python3 sync_test.py          # GitHub sync with a simulated GitHub and two devices

Both print only failures and a count. Nothing goes to the real model or to GitHub, and all keys in here are fake.

- `mock.js`: the fake model. It recognises a step by the start of its system prompt, so update it when a prompt's first words change. `R.<step>` sets an answer, `D.<step>` a delay, `calls` records every prompt.
- `story.json`: the story the tests play in.
- `old-save.json`: a save from the first version, to prove that old stories still load.
- `ready.py`: every goto and reload waits until the engine has opened its storage.
- Screenshots land in `/tmp/rpe-*.png`.

## Test version

`beta/index.html` is a separate test version. Under `/beta/` it uses its own storage names (`rpebeta.` instead of `rpe.`), has no GitHub sync and only reads the entries of the normal version. The names depend only on the address, so to make it the normal version, copy it over `index.html`.

    python3 engine_test.py beta          # all checks, on the test version (beta_checks.py now runs for both)
    python3 sync_test.py beta
    python3 beta_storage_test.py         # both versions in one browser
    python3 vault_test.py beta           # the big storage: moving over, closing mid-save, tabs, refusals
    python3 engine_test.py beta travel   # only checks whose name contains "travel"

## Stress test

    python3 stress_test.py beta 60 80 100   # 60 stories with 80 random moves each, first seed 100. Without "beta": the normal version

Random moves (send, stop, rewrite, versions, delete, undo, edit, branch, travel, switches, damaged saves) with random and partly broken answers. After every move it checks that nothing leaks into a prompt, nothing changes by saving and loading, and undoing leads back. The same seed repeats the same moves.

Since 31 December 2026 the normal version is the same file as the test version. The last one before that is commit `6182138`.
