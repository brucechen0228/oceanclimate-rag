import re

_HEADING_RE = re.compile(r'^(#{1,6})\s+(.+?)\s*#*\s*$')
_TABLE_SEP_RE = re.compile(r'^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$')
_SENTENCE_SPLIT_RE = re.compile(r'(?<=[。！？!?；;])|(?<=\.)(?=\s|$)')


def _char_split(text: str, size: int, overlap: int) -> list[str]:
    text = text.strip()
    if not text:
        return []
    eff_overlap = min(overlap, max(0, size - 1))
    step = max(1, size - eff_overlap)
    out = []
    for start in range(0, len(text), step):
        out.append(text[start:start + size])
        if start + size >= len(text):
            break
    return out


def _is_table_start(lines: list[str], idx: int) -> bool:
    if idx + 1 >= len(lines):
        return False
    header = lines[idx]
    sep = lines[idx + 1]
    if '|' not in header or '|' not in sep:
        return False
    return bool(_TABLE_SEP_RE.match(sep))


def _parse_sections(text: str) -> list[tuple[list[str], list[tuple[str, str]]]]:
    """Parse markdown into sections: [(heading_stack, [(block_type, content), ...])]."""
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    sections: list[tuple[list[str], list[tuple[str, str]]]] = []
    heading_stack: list[tuple[int, str]] = []
    current_blocks: list[tuple[str, str]] = []

    def flush_section():
        nonlocal current_blocks
        if current_blocks:
            sections.append(([h for _, h in heading_stack], current_blocks))
            current_blocks = []

    i = 0
    n = len(lines)
    in_fence = False
    para_lines: list[str] = []

    def flush_para():
        nonlocal para_lines
        if para_lines:
            joined = '\n'.join(para_lines).strip()
            if joined:
                current_blocks.append(('para', joined))
            para_lines = []

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith('```'):
            in_fence = not in_fence
            para_lines.append(line)
            i += 1
            continue

        if not in_fence:
            h_match = _HEADING_RE.match(line)
            if h_match:
                flush_para()
                flush_section()
                level = len(h_match.group(1))
                title = f"{h_match.group(1)} {h_match.group(2).strip()}"
                while heading_stack and heading_stack[-1][0] >= level:
                    heading_stack.pop()
                heading_stack.append((level, title))
                i += 1
                continue

            if not stripped:
                flush_para()
                i += 1
                continue

            if _is_table_start(lines, i):
                flush_para()
                table_lines = [lines[i].rstrip(), lines[i + 1].rstrip()]
                i += 2
                while i < n and lines[i].strip() and '|' in lines[i]:
                    table_lines.append(lines[i].rstrip())
                    i += 1
                current_blocks.append(('table', '\n'.join(table_lines)))
                continue

        para_lines.append(line)
        i += 1

    flush_para()
    flush_section()
    return sections


def _make_prefix(headings: list[str], size: int) -> str:
    if not headings:
        return ''
    # Try full heading path; if too long for size, trim outermost headings so body still has room
    for start in range(len(headings)):
        candidate = ' > '.join(headings[start:]) + '\n\n'
        if len(candidate) < size:
            return candidate
    return ''


def _split_long_paragraph(para: str, budget: int, overlap: int) -> list[str]:
    if len(para) <= budget:
        return [para]
    parts = [p.strip() for p in _SENTENCE_SPLIT_RE.split(para) if p and p.strip()]
    if len(parts) <= 1:
        return _char_split(para, budget, overlap)

    out: list[str] = []
    buf = ''
    for sent in parts:
        if len(sent) > budget:
            if buf:
                out.append(buf)
                buf = ''
            out.extend(_char_split(sent, budget, overlap))
            continue
        if not buf:
            buf = sent
        elif len(buf) + 1 + len(sent) <= budget:
            sep = '' if buf[-1] in '。！？；' else ' '
            buf = f'{buf}{sep}{sent}'
        else:
            out.append(buf)
            buf = sent
    if buf:
        out.append(buf)
    return out


def _split_table(table_text: str, budget: int, overlap: int) -> list[str]:
    if len(table_text) <= budget:
        return [table_text]
    lines = table_text.split('\n')
    header = '\n'.join(lines[:2])
    rows = lines[2:]
    if not rows or len(header) + 2 >= budget:
        return _char_split(table_text, budget, overlap)

    out: list[str] = []
    cur_rows: list[str] = []
    cur_len = len(header)

    for row in rows:
        if len(header) + 1 + len(row) > budget:
            if cur_rows:
                out.append(header + '\n' + '\n'.join(cur_rows))
                cur_rows = []
                cur_len = len(header)
            out.extend(_char_split(row, budget, overlap))
            continue

        if cur_len + 1 + len(row) <= budget:
            cur_rows.append(row)
            cur_len += 1 + len(row)
        else:
            if cur_rows:
                out.append(header + '\n' + '\n'.join(cur_rows))
            cur_rows = [row]
            cur_len = len(header) + 1 + len(row)

    if cur_rows:
        out.append(header + '\n' + '\n'.join(cur_rows))
    return out


def chunks(text, size=1200, overlap=200):
    if not 0 <= overlap < size:
        raise ValueError('Invalid overlap')
    text = text.strip()
    if not text:
        return

    sections = _parse_sections(text)
    for headings, blocks in sections:
        prefix = _make_prefix(headings, size)
        budget = size - len(prefix)
        buf = ''

        for btype, content in blocks:
            if btype == 'table':
                if not buf and len(content) <= budget:
                    buf = content
                elif buf and len(buf) + 2 + len(content) <= budget:
                    buf = f'{buf}\n\n{content}'
                else:
                    if buf:
                        yield f'{prefix}{buf}'
                        buf = ''
                    pieces = _split_table(content, budget, overlap)
                    for piece in pieces[:-1]:
                        yield f'{prefix}{piece}'
                    buf = pieces[-1] if pieces else ''
            else:
                if len(content) <= budget:
                    if not buf:
                        buf = content
                    elif len(buf) + 2 + len(content) <= budget:
                        buf = f'{buf}\n\n{content}'
                    else:
                        yield f'{prefix}{buf}'
                        buf = content
                else:
                    if buf:
                        yield f'{prefix}{buf}'
                        buf = ''
                    pieces = _split_long_paragraph(content, budget, overlap)
                    for piece in pieces[:-1]:
                        yield f'{prefix}{piece}'
                    buf = pieces[-1] if pieces else ''

        if buf:
            yield f'{prefix}{buf}'
