# cujep

Use cujep when you want ulid sort on UUIDs and IDs to fail loudly in CI instead of quietly in production.

Ulid sort checks for UUIDs and IDs (typescript, single file, no dependencies)

## Documentation

- [Usage](./USAGE.md)
- [Design](./DESIGN.md)

## Quick start

```sh
npx cujep sample.uuid
```

From code:

```ts
import { run } from "./index";

process.exitCode = run(["--apply", "sample.uuid"]);
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

What goes wrong in practice: the nil UUID (all zeros) often slips through validation; and separately, UUID version 7 is time-ordered, version 4 is random.

## Setup

```sh
npm install github:tahuq/cujep
```

Zero dependencies; requires Node 20 or newer.

## Checks

- Some systems store UUIDs with braces or without hyphens.
- Uppercase and lowercase hex forms denote the same UUID.
- Byte order of UUIDs differs in some Microsoft formats.

## Command-line options

| Option | Effect |
|---|---|
| `--apply` | write fixes to a new file |
| `--no-output` | only the exit status matters |
| `--stop` | halt after the first failing check |
| `--first N` | check only the first N identifiers |

## Not supported

No automatic repair of broken identifiers; they are listed instead.

## Common questions

**Same input, same output?**
Yes, byte for byte.

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.


## Reporting issues

Open an issue with the smallest identifier that shows the problem.

## Reference

The nil UUID (all zeros) often slips through validation. UUID version 7 is time-ordered, version 4 is random. Some systems store UUIDs with braces or without hyphens. Uppercase and lowercase hex forms denote the same UUID. Byte order of UUIDs differs in some Microsoft formats. ULIDs use Crockford base32 and sort lexically by time.

## Example run

```
[FIXABLE] cujep identifier=1 the nil UUID (all zeros) often slips through validation
[WARN] cujep identifier=2 UUID version 7 is time-ordered, version 4 is random
[OK] cujep identifier=3 some systems store UUIDs with braces or without hyphens
[FIXABLE] cujep identifier=4 uppercase and lowercase hex forms denote the same UUID
[OK] cujep identifier=5 byte order of UUIDs differs in some Microsoft formats
[OK] cujep identifier=6 ULIDs use Crockford base32 and sort lexically by time
[OK] cujep identifier=7 the nil UUID (all zeros) often slips through validation
[OK] cujep identifier=8 UUID version 7 is time-ordered, version 4 is random
[FIXABLE] cujep identifier=9 some systems store UUIDs with braces or without hyphens
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Results on stdout, errors on stderr. Unclear input is flagged rather than interpreted. Stable ordering of results.

## Releases

- No release yet.
