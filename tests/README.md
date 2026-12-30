# Tests

    pip install playwright        # plus Chrome or `playwright install chromium`
    python3 engine_test.py        # the engine with a mocked model
    python3 sync_test.py          # GitHub sync with a simulated GitHub and two devices

Both print only failures and a count. Nothing goes to the real model or to GitHub, and all keys in here are fake.

- `mock.js`: the fake model. It recognises a step by the start of its system prompt, so update it when a prompt's first words change. `R.<step>` sets an answer, `D.<step>` a delay, `calls` records every prompt.
- `story.json`: the story the tests play in.
- `old-save.json`: a save from the first version, to prove that old stories still load.
- Screenshots land in `/tmp/rpe-*.png`.
