"""Read the game's text files and the translation tables, and write translated files."""
import csv
import hashlib
import re

ENTRY = re.compile(r'^(?P<head>\s*(?P<name>\$?[\w-]+)(?P<plat>\s*<[^>]*>)?\s*=\s*")'
                   r'(?P<text>(?:[^"\\]|\\.)*)(?P<tail>".*)$')
GROUP = re.compile(r'^\s*\[(\w+)\]\s*$')
PLACEHOLDER = re.compile(r'\{\}|\$[12](?!\d)')
MARKS = ('\\n', '*', '<<', '>>', '[')


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def walk(text):
    """Yield (line, match, id) for every line; match and id are None outside entries."""
    group = '-'
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        body = line.rstrip('\r\n')
        g = GROUP.match(body)
        m = None if g else ENTRY.match(body)
        if g:
            group = g[1]
        elif not m and body.strip() and not body.lstrip().startswith('//'):
            raise ValueError(f'line {number}: cannot parse {body!r}')
        yield line, m, f"{group}/{m['name']}" + (' ' + m['plat'].strip() if m['plat'] else '') if m else None


def parse_loc(text):
    out = {}
    for _, m, key in walk(text):
        if m:
            if key in out:
                raise ValueError(f'duplicate id {key}')
            out[key] = m['text']
    return out


def translate_loc(text, table):
    """Replace only the quoted text, so comments, order and spacing stay as they are."""
    out = []
    for line, m, key in walk(text):
        if m:
            body = line.rstrip('\r\n')
            line = m['head'] + table[key]['target'] + m['tail'] + line[len(body):]
        out.append(line)
    return ''.join(out)


def read_rows(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def load_table(path):
    table = {}
    for row in read_rows(path):
        if row['id'] in table:
            raise ValueError(f'duplicate id {row["id"]}')
        table[row['id']] = row
    return table


def load_subtitles(path):
    """Return {file: [rows in order]}."""
    files = {}
    for row in read_rows(path):
        rows = files.setdefault(row['file'], [])
        if int(row['number']) != len(rows) + 1:
            raise ValueError(f'{row["file"]}: entry {row["number"]} is out of order')
        rows.append(row)
    return files


def bare_stops(text):
    """Interface sentences without a comma must not end in a full stop."""
    parts = re.findall(r'[^。！？]*[。！？]|[^。！？]+$', text)
    return [p for p in parts if p.endswith('。') and not re.search('[，、]', p)]


def check(source, table):
    problems = [f'{k}: missing translation' for k in source.keys() - table.keys()]
    problems += [f'{k}: not in the game file' for k in table.keys() - source.keys()]
    for key in source.keys() & table.keys():
        src, dst, role = source[key], table[key]['target'], table[key]['role']
        if table[key]['source_sha256'] != sha(src):
            problems.append(f'{key}: source text changed, review the translation')
        if not dst.strip():
            problems.append(f'{key}: empty translation')
        if sorted(PLACEHOLDER.findall(src)) != sorted(PLACEHOLDER.findall(dst)):
            problems.append(f'{key}: placeholders differ')
        problems += [f'{key}: count of {m!r} differs' for m in MARKS if src.count(m) != dst.count(m)]
        if re.search(r'"|\\(?!n)', dst):
            problems.append(f'{key}: quote or unknown escape')
        if '—' in dst:
            problems.append(f'{key}: dash is not allowed')
        if re.search(r'[\u4e00-\u9fff][,.!?:;]|[,!?;][\u4e00-\u9fff]|\.\.\.', dst):
            problems.append(f'{key}: ASCII punctuation in Chinese text')
        if role not in ('story', 'dialogue', 'other'):
            problems.append(f'{key}: unknown role {role}')
        if role == 'other':
            problems += [f'{key}: full stop after a sentence without a comma: {p}' for p in bare_stops(dst)]
    return sorted(problems)


def split_srt(text):
    """Return [(number line, time line, text)]."""
    blocks = [b.split('\n') for b in re.split(r'\n\s*\n', text.replace('\r\n', '\n').strip()) if b.strip()]
    if any(len(b) < 3 or '-->' not in b[1] for b in blocks):
        raise ValueError('unexpected subtitle layout')
    return [(b[0], b[1], '\n'.join(b[2:])) for b in blocks]


def translate_srt(data, rows):
    """Keep the original numbering and timing, replace the text."""
    blocks = split_srt(data.decode('utf-8-sig'))
    if [sha(t) for *_, t in blocks] != [r['source_sha256'] for r in rows]:
        raise ValueError(f'{rows[0]["file"]}: source text changed, review the translation')
    out = [f'{n}\n{time}\n' + r['target'].replace('\\n', '\n') for (n, time, _), r in zip(blocks, rows)]
    return b'\xef\xbb\xbf' + ('\n\n'.join(out) + '\n').encode('utf-8')


def subtitle_files(subtitles, old_cuts):
    """Every subtitle file of the game and its rows, the 1997 videos included."""
    old = {name.replace('movie/', old_cuts + '/', 1): rows for name, rows in subtitles.items() if name.startswith('movie/')}
    return subtitles | old
