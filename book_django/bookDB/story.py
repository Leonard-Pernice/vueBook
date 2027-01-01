"""Reading the story: what the situation is at the start of a chapter and how it changes."""
from collections import defaultdict
from decimal import Decimal

from django.db.models import OuterRef, Subquery

from .models import (
    Achievement, CharacterState, CurrencyState, ItemState, PlayerState, QuestState,
    RelationshipState, SkillState, StatState,
)

STATE_MODELS = {
    'characters': CharacterState,
    'players': PlayerState,
    'stats': StatState,
    'skills': SkillState,
    'quests': QuestState,
    'items': ItemState,
    'relationships': RelationshipState,
    'currencies': CurrencyState,
}


def own_fields(model, *excluded):
    return [f.attname for f in model._meta.concrete_fields if f.name not in excluded]


STATE_FIELDS = {kind: own_fields(model, 'id', 'paragraph', 'subject') for kind, model in STATE_MODELS.items()}
SUBJECT_FIELDS = {kind: own_fields(model._meta.get_field('subject').related_model, 'book') for kind, model in STATE_MODELS.items()}
ACHIEVEMENT_FIELDS = own_fields(Achievement, 'paragraph')


def states_before(kind, book, chapter_number):
    """The latest state of everything of this kind, as of the start of a chapter."""
    model = STATE_MODELS[kind]
    subjects = model._meta.get_field('subject').related_model
    path = {'characters': 'book', 'players': 'book', 'items': 'character__book'}.get(kind, 'player__book')
    latest = model.objects.filter(
        subject=OuterRef('pk'), paragraph__chapter__number__lt=chapter_number,
    ).order_by('-paragraph__chapter__number', '-paragraph__position')
    ids = subjects.objects.filter(**{path: book}).values(latest=Subquery(latest.values('pk')[:1]))
    return model.objects.filter(pk__in=ids).select_related('subject').order_by('subject_id')


def _plain(source, fields):
    values = {field: getattr(source, field) for field in fields}
    return {key: float(value) if isinstance(value, Decimal) else value for key, value in values.items()}


def _flat(kind, state):
    return {**_plain(state, STATE_FIELDS[kind]), **_plain(state.subject, SUBJECT_FIELDS[kind])}


def chapter_contents(chapter):
    """Everything needed to read a chapter, in a fixed number of queries."""
    initial, events = {}, defaultdict(lambda: defaultdict(list))
    for kind, model in STATE_MODELS.items():
        initial[kind] = [_flat(kind, state) for state in states_before(kind, chapter.book, chapter.number)]
        for state in model.objects.filter(paragraph__chapter=chapter).select_related('subject', 'paragraph'):
            events[state.paragraph.position][kind].append(_flat(kind, state))

    earned = Achievement.objects.filter(paragraph__chapter__book=chapter.book).select_related('paragraph__chapter')
    earned = earned.defer('paragraph__chapter__source').order_by('paragraph__chapter__number', 'paragraph__position')
    initial['achievements'] = [
        _plain(a, ACHIEVEMENT_FIELDS) for a in earned.filter(paragraph__chapter__number__lt=chapter.number)]
    for achievement in earned.filter(paragraph__chapter=chapter):
        events[achievement.paragraph.position]['achievements'].append(_plain(achievement, ACHIEVEMENT_FIELDS))

    return {
        'main_player': chapter.main_player_id,
        'paragraphs': [_plain(p, ['position', 'kind', 'text', 'exp', 'details']) for p in chapter.paragraphs.all()],
        'initial': initial,
        'events': events,
    }
