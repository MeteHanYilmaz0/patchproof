# PatchProof

**Would your tests notice if `total >= 500` became `total > 500`?** PatchProof
checks changed integer boundaries in one Python file by flipping one operator
at a time and running the existing unittest suite. A surviving mutation is a
test-coverage lead, not proof of a bug.

## Try the shipping example

From this checkout with Python 3.10 or newer:

```sh
python patchproof.py --demo
```

The shipping rule grants free shipping at 500. First the demo tests only 499
and 501; then it adds `self.assertTrue(free_shipping(500))` in a temporary
copy. Look for these two results from the **same** mutation:

```text
MISSED       shipping.py:2  >= → >  | try total = 500
CAUGHT       shipping.py:2  >= → >  | try total = 500
```

## Take the CLI to another checkout

```sh
python tools/build_zipapp.py
python dist/patchproof.pyz --demo
```

Copy just `dist/patchproof.pyz` to a machine with Python 3.10+. The app and
demo are bundled; building and running require no pip install, network, or AI
API. Run it with Python, or on Unix place the executable on your PATH as
`patchproof`. There is no package registry or release download involved.
The app includes the full [MIT license](LICENSE); open the .pyz as a ZIP and
read the top-level `LICENSE` entry.

## Review one file

```sh
python dist/patchproof.pyz demo shipping.py demo/before.txt --html report.html
```

Replace `demo` with a **trusted** project directory, `shipping.py` with the
file relative to that directory, and `demo/before.txt` with a UTF-8 snapshot
of the file before your patch (path relative to the current working directory
or absolute). Save the optional HTML report outside the project.
[Example report](PatchProof-Demo.html) · [After adding the test](PatchProof-Fixed.html)

| Result | Meaning |
| --- | --- |
| MISSED | Baseline and mutated suites both passed. Try the suggested boundary input. |
| CAUGHT | An assertion failed with the mutation. |
| INCONCLUSIVE | Timeout, runner error, changed test count, or another result that could not be classified. |

Checks at most 12 supported comparisons on added/replaced lines. The runner
uses unittest discovery and requires a passing, nonempty baseline. Exit code
0 means the check completed, including a MISSED result; 2 means the command
could not complete the check. The temporary checkout copy **is not a sandbox**:
the tests execute as you. Do not run it on fork PRs or other untrusted code.

## Development

```sh
python -m unittest discover -s tests -v
```

CI runs the repository's tests and packaged shipping demo only after pushes
to main. It does not execute incoming PR code, publish packages, or post
findings. Git diff input, pytest and broader language support are outside
this prototype's scope.
