# wrapdoc-cli

`wrapdoc` wraps Markdown prose to a fixed width while leaving fenced code blocks, headings, and list markers intact. It records each run in a local SQLite database so you can inspect recent formatting passes.

## Quick start

```bash
python -m wrapdoc notes.md --width 88
```

Install from a clone:

```bash
git clone https://github.com/altermier/wrapdoc-cli
cd wrapdoc-cli
python -m wrapdoc --help
```

## Flags

| Flag | Default | Description |
| --- | --- | --- |
| `file` | required unless `--stats` | Markdown file to read. |
| `--width`, `-w` | `88` | Target width; minimum `20`. |
| `--db` | `wrapdoc.sqlite3` | SQLite file for run history. |
| `--no-store` | off | Skip writing a history row. |
| `--stats` | off | Print the ten most recent runs. |

## Example

Input `notes.md`:

```markdown
This paragraph is long enough that it should be wrapped before the reader has to scroll sideways.

```python
print('code blocks keep their original line breaks')
```
```

Run:

```bash
python -m wrapdoc notes.md --width 48
```

Output:

```markdown
This paragraph is long enough that it should
be wrapped before the reader has to scroll
sideways.

```python
print('code blocks keep their original line breaks')
```
```

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Wrapped successfully, or stats printed. |
| `2` | Missing file, unreadable input, or width below 20. |

## History

The default database lives beside your working directory. Use `--db` to keep it with a project:

```bash
python -m wrapdoc notes.md --db .wrapdoc.sqlite3
python -m wrapdoc --stats --db .wrapdoc.sqlite3
```

## Tests

```bash
python -m unittest discover -s tests
```
