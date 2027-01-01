"""
Turns an imported chapter file into paragraphs and state changes.

A file looks like {"content": [[{"class": "statUnlocked", ...}, "text"], ...]} and may name
the chapter's main player with {"player": "Kale"}. That player is meant whenever an entry
does not say who it is about. Without it, every fourth chapter is Anna's, if she exists, and the
others belong to the first player.
"""
import math
import re
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.html import strip_tags

from . import formulas
from .models import (
    Achievement, Character, Currency, Item, Paragraph, Player, Quest, QuestState, Relationship, Skill, Stat,
)
from .story import STATE_FIELDS, STATE_MODELS, states_before

Kind = Paragraph.Kind

STAT_NAMES = {
    'vit': 'Vitality', 'str': 'Strength', 'agi': 'Agility', 'sp': 'Spirit', 'mom': 'Momentum',
    'cha': 'Charisma', 'con': 'Constitution', 'foc': 'Focus', 'end': 'Endurance', 'per': 'Perception',
    'spd': 'Speed', 'acc': 'Accuracy', 'eva': 'Evasion', 'stam': 'Stamina', 'intimidation': 'Intimidation',
    'control': 'Control', 'eleminsight': 'Elemental Insight', 'magicres': 'Magic Resistance',
    'physres': 'Physical Resistance', 'mentalres': 'Mental Resistance', 'mig': 'Might', 'sen': 'Sense',
    'log': 'Logic', 'int': 'Intuition', 'wil': 'Willpower', 'atr': 'Attractiveness',
}
COST_STATS = {'ap': 'Momentum', 'mp': 'Spirit', 'st': 'Charisma'}


class ImportProblem(Exception):
    """Something in the file that its author has to fix."""


@transaction.atomic
def import_chapter(book, number, source, title=None):
    defaults = {'source': source}
    if title is not None:
        defaults['title'] = title
    chapter, _ = book.chapters.update_or_create(number=number, defaults=defaults)
    rebuild(book, number)
    return chapter


@transaction.atomic
def delete_chapter(chapter):
    book, number = chapter.book, chapter.number
    chapter.delete()
    rebuild(book, number)


def rebuild(book, first_number):
    """Recalculate a chapter and everything after it, because later chapters build on it."""
    chapters = list(book.chapters.filter(number__gte=first_number))
    Paragraph.objects.filter(chapter__in=chapters).delete()
    # Whatever was only introduced in the removed paragraphs does not exist any more.
    Character.objects.filter(book=book, states=None).delete()
    Player.objects.filter(book=book, states=None).delete()
    for model in (Skill, Stat, Quest, Currency, Relationship):
        model.objects.filter(player__book=book, states=None).delete()
    Item.objects.filter(character__book=book, states=None).delete()

    story = Story(book, first_number)
    for chapter in chapters:
        story.play(chapter)


def key_of(kind, subject):
    if kind == 'characters':
        return full_name(subject.name + subject.lastname)
    if kind == 'players':
        return subject.name.lower()
    if kind == 'items':
        return subject.character_id, subject.name.lower()
    if kind == 'relationships':
        return subject.player_id, subject.npc_id
    return subject.player_id, subject.name.lower()


def full_name(name):
    """Files write both "JohnBrass" and "John Brass"."""
    return re.sub(r'\s+', '', name).lower()


def number(options, key, default=0):
    """Reads numbers such as "5", "-12" or "20 dmg"."""
    match = re.search(r'-?\d+(\.\d+)?', str(options.get(key, '')))
    return float(match.group()) if match else default


def integer(options, key, default=0):
    value = number(options, key, None)
    return default if value is None else int(value)


def text(options, *keys):
    return next((str(options[key]).strip() for key in keys if options.get(key)), '')


def choice(choices, value, label):
    for option in choices.values:
        if option.lower() == value.lower():
            return option
    raise ImportProblem(f'"{value}" is not a known {label}. Use one of: {", ".join(choices.values)}.')


def split_level(total):
    total = round(Decimal(total), 4)
    level = math.floor(total)
    return {'level': level, 'exp': total - level}


class Story:
    """The situation in the book, updated entry by entry."""

    def __init__(self, book, chapter_number):
        self.book = book
        self.latest = {
            kind: {key_of(kind, state.subject): state for state in states_before(kind, book, chapter_number)}
            for kind in STATE_MODELS
        }

    def play(self, chapter):
        self.chapter = chapter
        self.paragraphs = []
        self.changes = []
        self.achievements = []
        self.main_player_name = text(chapter.source, 'player')

        for index, entry in enumerate(chapter.source.get('content', []), start=1):
            try:
                self.add_entry(entry)
            except ImportProblem as problem:
                raise ImportProblem(f'Chapter {chapter.number}, entry {index}: {problem}') from problem
            except ValidationError as error:
                raise ImportProblem(f'Chapter {chapter.number}, entry {index}: {" ".join(error.messages)}') from error

        Paragraph.objects.bulk_create(self.paragraphs)
        for model in STATE_MODELS.values():
            model.objects.bulk_create([state for state in self.changes if isinstance(state, model)])
        Achievement.objects.bulk_create(self.achievements)
        chapter.main_player = self.player() if self.main_player_name or self.latest['players'] else None
        chapter.save(update_fields=['main_player'])

    def add_entry(self, entry):
        if isinstance(entry, str):
            options, content = {}, strip_tags(entry).strip()
        else:
            options, content = entry[0], entry[1].strip()
        if content:
            self.add_paragraph(Kind.TEXT, content)
        handler = self.HANDLERS.get(options.get('class'))
        if handler:
            handler(self, options)

    # --- Building blocks ---

    def add_paragraph(self, kind, content='', exp=None, details=None):
        self.paragraph = Paragraph(
            chapter=self.chapter, position=len(self.paragraphs) + 1, kind=kind, text=content,
            exp=None if exp is None else round(Decimal(exp), 4), details=details)
        self.paragraphs.append(self.paragraph)

    def change(self, kind, subject, **values):
        """Record new values for a subject at the current paragraph. Everything else stays as it was."""
        key = key_of(kind, subject)
        state = self.latest[kind].get(key)
        if state is None or state.paragraph is not self.paragraph:
            previous = {field: getattr(state, field) for field in STATE_FIELDS[kind]} if state else {}
            state = STATE_MODELS[kind](subject=subject, paragraph=self.paragraph, **previous)
            self.latest[kind][key] = state
            self.changes.append(state)
        for field, value in values.items():
            setattr(state, field, value)
        state.clean_fields(exclude=['paragraph', 'subject'])
        return state

    def define(self, kind, key, model, identity, **details):
        """Get or create a thing in the story and update its description."""
        state = self.latest[kind].get(key)
        subject = state.subject if state else model(**identity)
        for field, value in details.items():
            setattr(subject, field, value)
        subject.full_clean()
        subject.save()
        return subject

    def find(self, kind, key, description):
        try:
            return self.latest[kind][key]
        except KeyError:
            raise ImportProblem(f'{description} does not exist at this point in the story.') from None

    def player(self, name=''):
        name = name or self.main_player_name
        if name:
            return self.find('players', name.lower(), f'Player "{name}"').subject
        if not self.latest['players']:
            raise ImportProblem('There is no player yet. Add a playerInitialization entry first.')
        if self.chapter.number % 4 == 0 and 'anna' in self.latest['players']:
            return self.latest['players']['anna'].subject
        return min((state.subject for state in self.latest['players'].values()), key=lambda player: player.pk)

    def character(self, name):
        return self.find('characters', full_name(name), f'Character "{name}"').subject

    def stat(self, player, name):
        return self.find('stats', (player.pk, name.lower()), f'{player.name}\'s stat "{name}"')

    def move_bar(self, state, change):
        """Spend (negative) or recover points of a stat. Spending also trains the stat."""
        trained = formulas.trained_level(state.total, change, state.total) - state.subject.base - state.increased
        bar = min(state.bar + change, math.floor(state.total))
        self.change('stats', state.subject, trained=round(Decimal(trained), 4), bar=max(bar, 0))

    # --- Introducing things ---

    def add_character(self, options):
        name, lastname = text(options, 'name'), text(options, 'lastname')
        self.add_paragraph(Kind.CHARACTER)
        character = self.define(
            'characters', full_name(name + lastname), Character, {'book': self.book, 'name': name, 'lastname': lastname},
            gender=text(options, 'gender'), species=text(options, 'species') or 'Human', race=text(options, 'race'))
        self.change(
            'characters', character, information=text(options, 'information'), status=text(options, 'status'),
            **{field: integer(options, field, None) for field in ('age', 'height', 'weight')})

    def add_player(self, options):
        name = text(options, 'name')
        character = self.character(text(options, 'characterName'))
        self.add_paragraph(Kind.PLAYER)
        level = split_level(integer(options, 'level') + number(options, 'exp'))
        known = self.latest['players'].get(name.lower())
        points = known.skill_points if known else sum(map(formulas.skill_points, range(1, level['level'] + 1)))
        player = self.define('players', name.lower(), Player, {'book': self.book, 'name': name}, character=character)
        self.change(
            'players', player, type=text(options, 'typ') or 'Character', job=text(options, 'job'),
            title=text(options, 'title'), skill_points=integer(options, 'skillPoints', points), **level)

    def add_stat(self, options):
        player, name = self.player(text(options, 'player')), text(options, 'name')
        self.add_paragraph(Kind.STAT)
        stat = self.define(
            'stats', (player.pk, name.lower()), Stat, {'player': player, 'name': name}, base=integer(options, 'base'),
            ideal=choice(Stat.Ideal, text(options, 'idealValue') or 'max', 'idealValue'))
        state = self.change(
            'stats', stat, increased=integer(options, 'increased'),
            trained=round(Decimal(number(options, 'trained')), 4), bar=integer(options, 'bar'))
        if state.bar > state.total:
            raise ImportProblem(f'The bar of {name} ({state.bar}) is higher than the stat itself ({state.total:g}).')

    def add_skill(self, options):
        player, name = self.player(text(options, 'player')), text(options, 'name')
        stat = self.stat(player, text(options, 'modifier')).subject
        self.add_paragraph(Kind.SKILL)
        skill = self.define(
            'skills', (player.pk, name.lower()), Skill, {'player': player, 'name': name}, stat=stat,
            description=text(options, 'description'), type=text(options, 'typ'),
            **{cost: integer(options, cost) for cost in COST_STATS})
        self.change('skills', skill, **split_level(integer(options, 'level') + number(options, 'exp')))

    def add_quest(self, options):
        player, name = self.player(text(options, 'player')), text(options, 'name')
        self.add_paragraph(Kind.QUEST)
        quest = self.define(
            'quests', (player.pk, name.lower()), Quest, {'player': player, 'name': name},
            tier=integer(options, 'tier', 1), difficulty=integer(options, 'difficulty', 1),
            **{field: text(options, field) for field in (
                'description', 'optional_description', 'reward_title', 'reward', 'optional_reward')})
        level = self.latest['players'][player.name.lower()].level
        exp = formulas.exp_reward('quest', level, quest.tier, quest.difficulty)
        self.change('quests', quest, status=QuestState.Status.UNLOCKED, exp=round(Decimal(exp), 4))

    def add_item(self, options):
        owner = text(options, 'belongsTo')
        character = self.character(owner) if owner else self.player().character
        name, slot = text(options, 'name'), text(options, 'slot')
        self.add_paragraph(Kind.ITEM)
        item = self.define(
            'items', (character.pk, name.lower()), Item, {'character': character, 'name': name},
            type=text(options, 'typ'), slot=choice(Item.Slot, slot, 'slot') if slot else '',
            rarity=choice(Item.Rarity, text(options, 'rarity') or 'Common', 'rarity'),
            sell_value=integer(options, 'sellValue'),
            **{field: text(options, field) for field in ('creator', 'appearance', 'details', 'attributes')})
        quantity = integer(options, 'quantity', 1)
        is_equipped = quantity > 0 and text(options, 'isEquipped').lower() == 'true'
        if is_equipped and item.slot:
            self.check_slot(item)
        self.change(
            'items', item, quantity=quantity, charge=integer(options, 'charge'),
            durability=integer(options, 'durability', 100), is_equipped=is_equipped,
            in_inventory=quantity > 0 and not is_equipped and text(options, 'inInventory').lower() != 'false')

    def check_slot(self, item):
        worn = [
            state.subject.name for state in self.latest['items'].values()
            if state.is_equipped and state.subject.slot == item.slot
            and state.subject.character_id == item.character_id and state.subject.pk != item.pk]
        if len(worn) >= Item.SLOT_CAPACITY.get(item.slot, 1):
            raise ImportProblem(f'Cannot equip "{item.name}": the {item.slot} slot already holds {", ".join(worn)}.')

    def add_relationship(self, options):
        player, npc = self.player(text(options, 'player')), self.character(text(options, 'npc'))
        self.add_paragraph(Kind.RELATIONSHIP)
        relationship = self.define('relationships', (player.pk, npc.pk), Relationship, {'player': player, 'npc': npc})
        self.change('relationships', relationship, score=integer(options, 'score'), description=text(options, 'description'))

    def add_currency(self, options):
        player, name = self.player(text(options, 'player')), text(options, 'name')
        self.add_paragraph(Kind.CURRENCY)
        currency = self.define('currencies', (player.pk, name.lower()), Currency, {'player': player, 'name': name})
        self.change('currencies', currency, amount=round(Decimal(number(options, 'amount')), 2))

    # --- Things that happen ---

    def reward_exp(self, options):
        """A kill, an achievement or a completed quest: all of them give exp and can cause a level-up."""
        kind = text(options, 'type')
        if kind not in ('monster', 'achievement', 'quest'):
            raise ImportProblem(f'"{kind}" is not a known killmsg type. Use monster, achievement or quest.')
        player = self.player(text(options, 'character'))
        before = self.latest['players'][player.name.lower()]
        power = integer(options, 'power')
        tier, difficulty = integer(options, 'tier'), integer(options, 'difficulty', power)
        quest = None
        if kind == 'quest':
            name = text(options, 'quest', 'content')
            quest = self.find('quests', (player.pk, name.lower()), f'{player.name}\'s quest "{name}"').subject
            tier, difficulty = integer(options, 'tier', quest.tier), integer(options, 'difficulty', quest.difficulty)
        exp = round(Decimal(formulas.exp_reward(kind, before.level, tier, difficulty, power)), 4)
        after = split_level(before.level + before.exp + exp)

        self.add_paragraph(Kind(kind), text(options, 'content'), exp=exp)
        if quest:
            self.change('quests', quest, status=QuestState.Status.COMPLETED, exp=exp)
        elif kind == 'achievement':
            achievement = Achievement(
                player=player, paragraph=self.paragraph, name=text(options, 'achievement', 'content'),
                description=text(options, 'description'), reward=text(options, 'reward'),
                tier=tier, difficulty=difficulty, exp=exp)
            achievement.clean_fields(exclude=['paragraph'])
            if any(a.player == player and a.name == achievement.name for a in self.achievements) \
                    or Achievement.objects.filter(player=player, name=achievement.name).exists():
                raise ImportProblem(f'{player.name} already has the achievement "{achievement.name}".')
            self.achievements.append(achievement)

        if after['level'] > before.level and player == self.player():
            self.add_paragraph(Kind.LEVEL_UP, formulas.level_up_text(before.level, after['level']))
            for state in list(self.latest['stats'].values()):
                if state.subject.player_id == player.pk:
                    full = state.subject.ideal == Stat.Ideal.MAX
                    self.change('stats', state.subject, bar=max(math.floor(state.total), 0) if full else 0)
        gained = sum(map(formulas.skill_points, range(before.level + 1, after['level'] + 1)))
        self.change('players', player, skill_points=before.skill_points + gained, **after)

    def choose_skill(self, options):
        """Spend a skill point on one of several skills. A skillUnlocked entry then describes the chosen one."""
        player, chosen = self.player(text(options, 'player', 'character')), text(options, 'chosen')
        choices = []
        while name := text(options, f'choice_{len(choices) + 1}'):
            choices.append({'name': name, 'description': text(options, f'choice_text_{len(choices) + 1}')})
        picked = next((option['name'] for option in choices if option['name'].lower() == chosen.lower()), None)
        if picked is None:
            raise ImportProblem(f'The chosen skill "{chosen}" is not one of the choices.')
        points = self.latest['players'][player.name.lower()].skill_points
        if points < 1:
            raise ImportProblem(f'{player.name} has no skill point to spend.')
        self.add_paragraph(Kind.SKILL_CHOICE, details={'options': choices, 'chosen': picked})
        self.change('players', player, skill_points=points - 1)

    def use_skill(self, options):
        player, name = self.player(text(options, 'character')), text(options, 'skill')
        skill = self.find('skills', (player.pk, name.lower()), f'{player.name}\'s skill "{name}"')
        self.add_paragraph(Kind.SKILL_USED)
        cost = next((cost for cost in COST_STATS if integer(options, cost)), None)
        if cost is None:
            return
        change, paid_with = integer(options, cost), self.stat(player, COST_STATS[cost])
        level = formulas.trained_level(skill.level + float(skill.exp), change, paid_with.total)
        self.change('skills', skill.subject, **split_level(level))
        if skill.subject.stat_id != paid_with.subject_id:
            trained = self.stat(player, skill.subject.stat.name)
            total = formulas.trained_level(trained.total, change, trained.total)
            self.change('stats', trained.subject, trained=round(Decimal(total - trained.subject.base - trained.increased), 4))
        self.move_bar(paid_with, change)

    def spend_stat_points(self, options):
        player = self.player(text(options, 'character'))
        self.add_paragraph(Kind.STAT)
        for short, name in STAT_NAMES.items():
            points = max(integer(options, short), integer(options, name))
            if points > 0:
                state = self.stat(player, name)
                self.change('stats', state.subject, increased=state.increased + points, bar=state.bar + points)

    def change_bar(self, options, stat_name):
        player = self.player(text(options, 'character'))
        self.add_paragraph(Kind.STAT)
        self.move_bar(self.stat(player, stat_name), integer(options, 'dmg'))

    def take_damage(self, options):
        self.change_bar(options, 'Vitality')

    def stimulate(self, options):
        self.change_bar(options, 'Charisma')

    HANDLERS = {
        'characterInitialization': add_character,
        'playerInitialization': add_player,
        'statUnlocked': add_stat,
        'skillUnlocked': add_skill,
        'questUnlocked': add_quest,
        'itemInitialization': add_item,
        'relationshipInitialization': add_relationship,
        'currencyInitialization': add_currency,
        'killmsg': reward_exp,
        'skillChoice': choose_skill,
        'apUsed': use_skill,
        'mpUsed': use_skill,
        'stUsed': use_skill,
        'statSpent': spend_stat_points,
        'dmgtaken': take_damage,
        'stim': stimulate,
    }
