#!/bin/sh
# All local checks with one command: sh tests/run.sh   (about 40 minutes; needs Node 22.13+, Python with playwright, Google Chrome; CHROME=/path if it is elsewhere)
# Stops with a non-zero code at the first failure. Nothing is sent outside this computer.
set -e
cd "$(dirname "$0")/.."
node --no-warnings tests/order-validation.test.mjs
node --no-warnings tests/server.test.mjs
python3 tests/ui_test.py buy rest
python3 tests/ui_test.py checkout others
python3 tests/ui_test.py scroll
python3 tests/ui_test.py langs
if command -v WebKitWebDriver >/dev/null && command -v xvfb-run >/dev/null; then xvfb-run -a -s "-screen 0 1600x1000x24" python3 tests/webkit_test.py; else echo "SKIPPED webkit: apt install webkit2gtk-driver xvfb, pip install selenium"; fi
echo "ALL PASS"
