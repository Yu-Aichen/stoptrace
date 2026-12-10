# StopTrace

Offline log review for simulated robot stops. StopTrace checks the 500 ms before the first stop and links each result to the actual log rows. Try the low-voltage, stale encoder, incomplete evidence, conflicting evidence, no repeated pattern and missing-stop examples shipped in the page.

## Run

Open `StopTrace.html` in a modern browser. No install, account, hardware, model API or internet connection is needed. The examples are synthetic. The demo thresholds are illustrative. Neither a detected pattern nor its absence proves any real cause, and the software does not control a robot.

## Reproduce the checks

- `node test_dom.cjs` checks six sample states and three error-and-recovery paths using a simulated DOM.
- `CHROMIUM_PATH=/path/to/chromium python3 test_browser.py` (with Python Playwright and Chromium available) verifies real browser interactions at 1280, 390 and 320 CSS pixels. It also saves screenshots in a local `qa-screens` folder.

## AI disclosure

ChatGPT helped implement the prototype, produce synthetic examples, write the tests and prepare the demo. The application itself uses explicit rules and does not call a model.

## License

[MIT](LICENSE).
