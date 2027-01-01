"""
Makes chapter files safe to share for debugging: every word of the story is replaced by a
made-up one of the same length, while tags, attributes, numbers and punctuation stay.

    python scramble.py "chapters/Chapter 1.html"                      the whole chapter
    python scramble.py "chapters/Chapter 1.html" --entries 120-130    only these entries
    python scramble.py chapters/*.html                                several that belong together

The results go to the folder "scrambled". Entry numbers are those in the import's error messages.
With --entries, everything else becomes empty, except that earlier game events stay (scrambled),
because later ones need them. Names get the same replacement in all files of one run.
"""
import argparse
import html
import json
import random
import re
import unicodedata
from pathlib import Path

OUTPUT = Path(__file__).parent / 'scrambled'

EVENTS = {
    'characterinitialization', 'playerinitialization', 'statunlocked', 'skillunlocked', 'questunlocked',
    'iteminitialization', 'relationshipinitialization', 'currencyinitialization', 'killmsg', 'apused', 'mpused',
    'stused', 'statspent', 'dmgtaken', 'stim', 'skillchoice', 'observecharacter',
}
STATS = {
    'vitality', 'strength', 'agility', 'spirit', 'momentum', 'charisma', 'constitution', 'focus', 'endurance',
    'perception', 'speed', 'accuracy', 'evasion', 'stamina', 'intimidation', 'control', 'elemental insight',
    'magic resistance', 'physical resistance', 'mental resistance', 'might', 'sense', 'logic', 'intuition',
    'willpower', 'attractiveness',
}
# Attribute values that have a fixed meaning. Anna is one of them, because every fourth chapter is hers.
VALUES = EVENTS | STATS | set('''
    head neck shoulders back chest wrist waist underpants legs feet hand ring trinket ranged earring
    trash common uncommon rare epic legendary myth artifact world
    max min true false monster achievement quest active passive basic kale anna
'''.split())
# Attributes that refer to something by name, so the same name needs the same replacement everywhere.
REFERENCES = set('''
    name lastname charactername player character npc belongsto skill quest content achievement modifier chosen
    choice_1 choice_2 choice_3 choice_4 choice_5 choice_6
'''.split())
ATTRIBUTES = REFERENCES | STATS | set('''
    class id style href src alt title type typ level exp power tier difficulty dmg ap mp st amount bar base
    increased trained idealvalue cost charge description optional_description durability gender ininventory
    information isequipped job quantity race rarity reward reward_title optional_reward score sellvalue
    skillpoints slot species status age height weight creator appearance details attributes
    choice_title_1 choice_title_2 choice_text_1 choice_text_2 choice_text_3 choice_text_4 choice_text_5
    choice_text_6 reward_1 reward_2
    vit str agi sp mom cha con foc end per spd acc eva stam eleminsight magicres physres mentalres mig sen log
    int wil atr
'''.split())
TAGS = set('''
    html head body title meta link style script div span p br hr b i u s em strong small mark del ins sub sup a
    img h1 h2 h3 h4 h5 h6 ul ol li blockquote pre code table thead tbody tr td th section article header footer
    main nav font center q cite progress
'''.split())

ENTITY = r'&(?:#\d+|#[xX][0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);?'
TOKEN = re.compile(rf'{ENTITY}|[A-Za-z]+|[^\W\d_]')
# A tag, also one whose quotes do not match up.
MARKUP = re.compile(r'''<!--.*?-->|<![^>]*>|</?([a-zA-Z][\w:-]*)((?:"[^"]*"|'[^']*'|[^"'>])*|[^>]*)>''', re.DOTALL)
ATTRIBUTE = re.compile(r'''([^\s="'<>/]+)(?:(\s*=\s*)("[^"]*"|'[^']*'|[^\s"'>]+))?''')
# The same as in the notebook, so that the entry numbers match.
PARAGRAPH = re.compile(r'<p\b((?:"[^"]*"|[^">])*)>(.*?)(?:</p>|(?=<p\b)|\Z)', re.DOTALL | re.IGNORECASE)
EVENT_CLASS = re.compile(r'''\bclass\s*=\s*["']?(\w+)''', re.IGNORECASE)


class Scrambler:
    def __init__(self, sources, keep=()):
        # Made-up words must not be words of the story by chance.
        self.avoid = {word.lower() for source in sources for word in re.findall('[A-Za-z]{3,}', source)}
        self.keep = {word.lower() for word in keep}
        self.names = {word: word for word in ('kale', 'anna')}
        self.unknown = 0

    def new_word(self, length):
        for _ in range(200):
            first = random.randrange(2)
            word = ''.join(random.choice(('aeiou', 'bcdfghjklmnprstvwz')[(i + first) % 2]) for i in range(length))
            if word not in self.avoid and word not in self.names.values():
                break
        return word

    def word(self, word, is_name=False):
        """A made-up word with the same length and capitals."""
        if word.lower() in self.keep:
            return word
        if is_name:
            new = self.names.setdefault(word.lower(), None) or self.new_word(len(word))
            self.names[word.lower()] = new
        else:
            new = self.new_word(len(word))
        return ''.join(b.upper() if a.isupper() else b for a, b in zip(word, new))

    def text(self, text, is_name=False):
        def replace(match):
            token = match.group()
            if token.startswith('&'):
                meaning = html.unescape(token)
                if meaning == token:  # not an entity, just "&" and a word
                    return '&' + self.text(token[1:], is_name)
                if re.search('[A-Za-z]', meaning):  # a letter in disguise, such as &#72;
                    return '&#120;'
                return token
            if token.isascii():
                # Names are written both "John Brass" and "JohnBrass".
                parts = re.findall('[A-Z]?[a-z]+|[A-Z]+(?![a-z])|[A-Z]', token) if is_name else [token]
                return ''.join(self.word(part, is_name) for part in parts)
            # Letters such as é stay, as they often cause the trouble. Other alphabets are replaced.
            return token if unicodedata.name(token, '').startswith('LATIN') else 'Ж' if token.isupper() else 'ж'
        return TOKEN.sub(replace, text)

    def value(self, name, value):
        name = name.lower()
        parts = re.split(r'(\s*,\s*)', value)
        return ''.join(
            part if part.strip().lower() in VALUES else self.text(part, name in REFERENCES) for part in parts)

    def key(self, name):
        if name.lower() in ATTRIBUTES | self.keep:
            return name
        new = self.text(name)
        self.unknown += new != name
        return new

    def attributes(self, text):
        result, end = [], 0
        for match in ATTRIBUTE.finditer(text):
            name, equals, value = match.groups()
            result += [self.text(text[end:match.start()]), self.key(name)]
            if equals:
                result += [equals, self.value(name, value) if value[0] not in '"\''
                           else value[0] + self.value(name, value[1:-1]) + value[0]]
            end = match.end()
        return ''.join(result) + self.text(text[end:])

    def markup(self, source):
        """HTML, or plain text."""
        result, end = [], 0
        for match in MARKUP.finditer(source):
            tag = match.group()
            result.append(self.text(source[end:match.start()]))
            end = match.end()
            if match.group(1) is None:
                result.append(tag if tag.lower() == '<!doctype html>' else self.text(tag))
                continue
            start, stop = match.span(1)
            start, stop = start - match.start(), stop - match.start()
            name = tag[start:stop]
            result += [tag[:start], name if name.lower() in TAGS else self.text(name), self.attributes(tag[stop:-1]), '>']
        return ''.join(result) + self.text(source[end:])

    def chapter_json(self, source, entries):
        chapter = json.loads(source)
        result = {}
        for key, value in chapter.items():
            if key != 'content':
                result[self.key(key)] = self.value(key, value) if isinstance(value, str) else None
        result['content'] = []
        for number, entry in enumerate(chapter['content'], start=1):
            options, text = ({}, entry) if isinstance(entry, str) else entry
            if not in_range(number, entries):
                text = ''
                if number > entries[1] or str(options.get('class', '')).lower() not in EVENTS:
                    options = {}
            options = {
                self.key(key): self.value(key, value) if isinstance(value, str) else value
                for key, value in options.items() if isinstance(value, (str, int, float))}
            text = self.markup(text)
            result['content'].append(text if isinstance(entry, str) else [options, text])
        return json.dumps(result, ensure_ascii='\\u' in source, indent=1)

    def check(self, result):
        """Words of the story that are still in the result. There should be none."""
        known = {word for group in (VALUES, ATTRIBUTES, TAGS, self.keep) for value in group for word in re.findall('[a-z]+', value)}
        known |= {'doctype', 'content', 'player', 'nbsp'}
        words = re.findall('[A-Za-z]{4,}', re.sub(ENTITY, ' ', result))
        return sorted({word.lower() for word in words} & self.avoid - known)


def in_range(number, entries):
    return entries is None or entries[0] <= number <= entries[1]


def cut(source, entries):
    """Empty every paragraph outside the range. Earlier events keep their attributes."""
    if entries is None:
        return source
    result, previous_end = [], 0
    for number, match in enumerate(PARAGRAPH.finditer(source), start=1):
        if in_range(number, entries):
            if number > entries[0]:
                result.append(source[previous_end:match.start()])
            result.append(match.group())
        else:
            event = EVENT_CLASS.search(match.group(1))
            is_needed = number < entries[0] and event and event.group(1).lower() in EVENTS
            result.append(f'\n<p{match.group(1) if is_needed else ""}></p>')
        previous_end = match.end()
    return ''.join(result)


def read(path):
    # Bytes that are not valid UTF-8 and the kind of line breaks survive, as they may be the problem.
    return path.read_bytes().decode('utf-8', 'surrogateescape')


def parse_range(text):
    first, _, last = text.partition('-')
    return int(first), int(last or first)


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('files', nargs='+', type=Path)
    parser.add_argument('--entries', type=parse_range, metavar='120-130')
    parser.add_argument('--keep', nargs='+', default=[], metavar='WORD', help='words that must stay as they are')
    parser.add_argument('--output', type=Path, default=OUTPUT)
    options = parser.parse_args(arguments)

    sources = {path: read(path) for path in options.files}
    scrambler = Scrambler(sources.values(), options.keep)
    options.output.mkdir(exist_ok=True)
    used_names = set()
    for index, (path, source) in enumerate(sources.items(), start=1):
        if path.suffix.lower() == '.json':
            try:
                result = scrambler.chapter_json(source, options.entries)
            except (ValueError, KeyError, TypeError, AttributeError) as error:
                raise SystemExit(f'{path} is not a valid chapter file ({type(error).__name__}). Scramble the HTML file instead.')
        else:
            result = scrambler.markup(cut(source, options.entries))
        # A file name may contain the chapter's title, so only the number is used.
        number = re.search(r'\d+', path.stem)
        name = f'Chapter{number.group()}' if number else f'File{index}'
        if name + path.suffix.lower() in used_names:
            name += f'-{index}'
        used_names.add(name + path.suffix.lower())
        target = options.output / (name + path.suffix.lower())
        left = scrambler.check(result)
        if left:
            print(f'NOT SAVED: {path} would still contain these words: {", ".join(left)}')
            continue
        target.write_bytes(result.encode('utf-8', 'surrogateescape'))
        print(f'Saved {target}')
    if scrambler.unknown:
        print(f'{scrambler.unknown} unknown attribute names were replaced too. If one of them matters, add --keep NAME.')
    print('Look through the result before you share it.')


if __name__ == '__main__':
    main()
