# ruriq

This repository holds ruriq, a dependency-free Python helper that makes bidi lint on text strings predictable.

ruriq: compact text utility for bidi lint (python)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about bidi lint
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/fehoz/ruriq/releases) and [wiki](https://github.com/fehoz/ruriq/wiki)

## Install

```sh
pip install git+https://github.com/fehoz/ruriq
```

No runtime dependencies. Tested with Python 3.10+.

## Usage

```sh
python -m ruriq input.txt
```

Or from code:

```python
from main import run

status = run(["--fix", "data.text"])
print(status)
```

Exit status is 0 when every string passes, 1 when something needs attention, 2 on bad input.

## Options

| Flag | What it does |
|---|---|
| `--report json` | print findings as one JSON object per line |
| `--stdin` | read from standard input instead of a file |
| `--fix` | write a corrected copy next to the input |
| `--quiet` | print nothing, only set the exit code |
| `--strict` | fail on the first problem instead of collecting all of them |

## Why

Two details cause most bugs here. First, the longest common subsequence is quadratic in time without pruning. Second, grapheme clusters, not code points, are what users see as characters.

## Edge cases it handles

- Whitespace includes more than space and tab in Unicode.
- Unicode normalization (NFC vs NFD) changes byte-level comparisons.
- A similarity ratio needs a stated denominator to be comparable.
- Case folding is not the same as lowercasing for some scripts.

## FAQ

**Is the output stable?**
Yes. Findings are sorted, so two runs over the same input produce identical output.

**Can it run in CI?**
Yes. The exit codes are the contract; `--report json` gives machine-readable details.

**Why not use a bigger library?**
Use one if you already depend on it. This is for scripts and CI jobs where a single file is easier to audit.

**What about very large inputs?**
It streams strings where the format allows, so memory stays roughly flat.


## Contributing

Small pull requests with a test case are welcome.

## Background

The longest common subsequence is quadratic in time without pruning. Grapheme clusters, not code points, are what users see as characters. Whitespace includes more than space and tab in Unicode. Unicode normalization (NFC vs NFD) changes byte-level comparisons. A similarity ratio needs a stated denominator to be comparable. Case folding is not the same as lowercasing for some scripts.

## Example report

```
ruriq: string 1: ok - the longest common subsequence is quadratic in time without 
ruriq: string 2: fix - grapheme clusters, not code points, are what users see as ch
ruriq: string 3: ok - whitespace includes more than space and tab in Unicode
ruriq: string 4: warn - Unicode normalization (NFC vs NFD) changes byte-level compar
ruriq: string 5: ok - a similarity ratio needs a stated denominator to be comparab
ruriq: string 6: warn - case folding is not the same as lowercasing for some scripts
ruriq: string 7: fix - the longest common subsequence is quadratic in time without 
ruriq: string 8: ok - grapheme clusters, not code points, are what users see as ch
```

## Testing

The test suite feeds each edge case above through the main.py entry point and compares the report byte for byte with a stored expectation. Add a fixture and an expected report for every bug you fix.

## Design choices

Errors go to stderr and findings to stdout. Defaults are strict; flags relax them. There is no configuration file, only flags.

## Changelog

- 0.1.0: first release.
