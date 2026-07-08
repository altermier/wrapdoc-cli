#!/usr/bin/env python3
'''Wrap Markdown prose to a target width without touching fenced code.'''
from __future__ import annotations

import argparse
import re
import sys
import textwrap
from pathlib import Path
from typing import Iterator

from store import RunStore

FENCE_RE = re.compile(r'^(?P<indent>\s*)(?P<fence>`{3,}|~{3,})')
LIST_RE = re.compile(r'^(?P<indent>\s*)(?P<marker>[-*+]|\d+\.)\s+(?P<body>.*)$')
HEADING_RE = re.compile(r'^\s{0,3}#{1,6}\s+')

def _fence_marker(line: str) -> str | None:
    match = FENCE_RE.match(line)
    if not match:
        return None
    return match.group('fence')

def iter_blocks(text: str) -> Iterator[tuple[str, list[str]]]:
    lines = text.splitlines()
    buffer: list[str] = []
    index = 0
    while index < len(lines):
        line = lines[index]
        marker = _fence_marker(line)
        if marker is None:
            buffer.append(line)
            index += 1
            continue
        if buffer:
            yield 'text', buffer
            buffer = []
        block = [line]
        index += 1
        fence_char = marker[0]
        min_len = len(marker)
        while index < len(lines):
            candidate = lines[index]
            block.append(candidate)
            closing = _fence_marker(candidate)
            if closing and closing[0] == fence_char and len(closing) >= min_len and candidate.strip() == closing:
                index += 1
                break
            index += 1
        yield 'code', block
    if buffer:
        yield 'text', buffer

def _wrap_list_item(line: str, width: int) -> list[str]:
    match = LIST_RE.match(line)
    if not match:
        return [line.rstrip()]
    prefix = f"{match.group('indent')}{match.group('marker')} "
    body = match.group('body')
    if not body.strip():
        return [prefix.rstrip()]
    available = max(12, width - len(prefix))
    wrapped = textwrap.wrap(body, width=available, break_long_words=False, break_on_hyphens=False)
    if not wrapped:
        return [prefix.rstrip()]
    output = [prefix + wrapped[0]]
    pad = ' ' * len(prefix)
    output.extend(pad + part for part in wrapped[1:])
    return output

def wrap_text_lines(lines: list[str], width: int) -> list[str]:
    output: list[str] = []
    paragraph: list[str] = []

    def flush() -> None:
        nonlocal paragraph
        if not paragraph:
            return
        text = ' '.join(part.strip() for part in paragraph if part.strip())
        paragraph = []
        if not text:
            output.append('')
            return
        wrapped = textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
        output.extend(wrapped or [''])

    for line in lines:
        if not line.strip():
            flush()
            output.append('')
            continue
        if HEADING_RE.match(line):
            flush()
            output.append(line.rstrip())
            continue
        if LIST_RE.match(line):
            flush()
            output.extend(_wrap_list_item(line, width))
            continue
        paragraph.append(line)
    flush()
    return output

def wrap_markdown(text: str, width: int) -> str:
    if width < 20:
        raise ValueError('width must be at least 20')
    output: list[str] = []
    for kind, lines in iter_blocks(text):
        if kind == 'code':
            output.extend(line.rstrip() for line in lines)
        else:
            output.extend(wrap_text_lines(lines, width))
    return '\n'.join(output).rstrip() + '\n'

def parse_args(argv=None):
    parser = argparse.ArgumentParser(prog='wrapdoc', description='Wrap Markdown paragraphs to a target width.')
    parser.add_argument('file', nargs='?', help='Markdown file to read')
    parser.add_argument('--width', '-w', type=int, default=88, help='target width, minimum 20')
    parser.add_argument('--db', type=Path, default=Path('wrapdoc.sqlite3'), help='SQLite history file')
    parser.add_argument('--no-store', action='store_true', help='skip writing a history row')
    parser.add_argument('--stats', action='store_true', help='print recent runs and exit')
    return parser.parse_args(argv)

def _print_stats(db_path: Path) -> None:
    with RunStore(db_path) as store:
        rows = store.recent(10)
    if not rows:
        print('no runs recorded')
        return
    for row in rows:
        print(row['created_at'], row['width'], row['source_path'])

def main(argv=None):
    args = parse_args(argv)
    if args.stats:
        _print_stats(args.db)
        return 0
    if not args.file:
        print('wrapdoc: file is required unless --stats is used', file=sys.stderr)
        return 2
    try:
        source = Path(args.file)
        text = source.read_text(encoding='utf-8')
        wrapped = wrap_markdown(text, args.width)
    except (OSError, ValueError) as exc:
        print(f'wrapdoc: {exc}', file=sys.stderr)
        return 2
    sys.stdout.write(wrapped)
    if not args.no_store:
        with RunStore(args.db) as store:
            store.record(str(source), args.width, len(text.splitlines()), len(wrapped.splitlines()))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
