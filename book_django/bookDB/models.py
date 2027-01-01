"""
The story database.

Things that exist in the story (a stat, a quest, an item...) have exactly one row.
Whenever one of them changes, a *state* row records the new values and the paragraph
where it happened. The situation at any point in the book is therefore the latest state
at or before that paragraph, and nothing has to be copied from chapter to chapter.
"""
from django.conf import settings
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError('An email address is required.')
        user = self.model(email=email.lower(), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        return self.create_user(email, password, is_staff=True, is_superuser=True, **extra)

    def get_by_natural_key(self, email):
        return self.get(email=email.lower())


class User(AbstractUser):
    """People log in with their email address."""
    username = None
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        constraints = [models.UniqueConstraint(Lower('email'), name='user_email_ignoring_case')]


# --- Text ---------------------------------------------------------------------------------

class Book(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='books')
    title = models.CharField(max_length=100)
    author = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.title


class Chapter(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='chapters')
    number = models.PositiveIntegerField()
    title = models.CharField(max_length=255, blank=True)
    image = models.ImageField(upload_to='chapters/', blank=True)
    main_player = models.ForeignKey('Player', on_delete=models.SET_NULL, null=True, blank=True, related_name='+')
    source = models.JSONField(default=dict, help_text='The imported file. Later chapters are recalculated from it.')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['number']
        constraints = [models.UniqueConstraint(fields=['book', 'number'], name='chapter_number_once_per_book')]

    def __str__(self):
        return f'{self.book}, chapter {self.number}'


class Paragraph(models.Model):
    class Kind(models.TextChoices):
        TEXT = 'text'
        MONSTER = 'monster'
        ACHIEVEMENT = 'achievement'
        QUEST = 'quest'
        LEVEL_UP = 'levelup'
        ITEM = 'item'
        CHARACTER = 'character'
        PLAYER = 'player'
        STAT = 'stat'
        SKILL = 'skill'
        SKILL_USED = 'skill_used'
        SKILL_CHOICE = 'skill_choice'
        RELATIONSHIP = 'relationship'
        CURRENCY = 'currency'

    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='paragraphs')
    position = models.PositiveIntegerField()
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.TEXT)
    text = models.TextField(blank=True)
    exp = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, help_text='1 is one full level.')
    details = models.JSONField(null=True, blank=True, help_text='For a skill choice: the options and the chosen one.')

    class Meta:
        ordering = ['chapter', 'position']
        constraints = [models.UniqueConstraint(fields=['chapter', 'position'], name='paragraph_position_once_per_chapter')]

    def __str__(self):
        return f'{self.chapter}, #{self.position}: {self.text[:40] or self.kind}'


# --- Things in the story --------------------------------------------------------------------

class Character(models.Model):
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='characters')
    name = models.CharField(max_length=255)
    lastname = models.CharField(max_length=255, blank=True)
    gender = models.CharField(max_length=50, blank=True)
    species = models.CharField(max_length=100, default='Human')
    race = models.CharField(max_length=100, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['book', 'name', 'lastname'], name='character_once_per_book')]

    def __str__(self):
        return f'{self.name} {self.lastname}'.strip()


class Player(models.Model):
    """A character who takes part in the game system, so has a level, stats and skills."""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='players')
    character = models.OneToOneField(Character, on_delete=models.CASCADE, related_name='player')
    name = models.CharField(max_length=255)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['book', 'name'], name='player_once_per_book')]

    def __str__(self):
        return self.name


class PlayerOwned(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='%(class)ss')
    name = models.CharField(max_length=255)

    class Meta:
        abstract = True
        constraints = [models.UniqueConstraint(fields=['player', 'name'], name='%(class)s_once_per_player')]

    def __str__(self):
        return f'{self.name} ({self.player})'


class Stat(PlayerOwned):
    class Ideal(models.TextChoices):
        MAX = 'max'
        MIN = 'min'

    base = models.IntegerField(default=0)
    ideal = models.CharField(max_length=3, choices=Ideal.choices, default=Ideal.MAX, help_text='Where a level-up moves the bar.')


class Skill(PlayerOwned):
    stat = models.ForeignKey(Stat, on_delete=models.CASCADE, related_name='skills', help_text='The stat that is trained by using this skill.')
    description = models.TextField(blank=True)
    type = models.CharField(max_length=255, blank=True)
    ap = models.IntegerField(default=0)
    mp = models.IntegerField(default=0)
    st = models.IntegerField(default=0)


class Quest(PlayerOwned):
    description = models.TextField(blank=True)
    optional_description = models.TextField(blank=True)
    tier = models.PositiveSmallIntegerField(default=1)
    difficulty = models.PositiveIntegerField(default=1)
    reward_title = models.CharField(max_length=255, blank=True)
    reward = models.TextField(blank=True)
    optional_reward = models.TextField(blank=True)


class Currency(PlayerOwned):
    class Meta(PlayerOwned.Meta):
        verbose_name_plural = 'currencies'


class Achievement(PlayerOwned):
    """Earned once and never changes, so it needs no separate state."""
    paragraph = models.ForeignKey(Paragraph, on_delete=models.CASCADE, related_name='achievements')
    description = models.TextField(blank=True)
    tier = models.PositiveSmallIntegerField(default=1)
    difficulty = models.PositiveIntegerField(default=1)
    reward = models.TextField(blank=True)
    exp = models.DecimalField(max_digits=12, decimal_places=4, default=0)


class Item(models.Model):
    class Rarity(models.TextChoices):
        TRASH = 'Trash'
        COMMON = 'Common'
        UNCOMMON = 'Uncommon'
        RARE = 'Rare'
        EPIC = 'Epic'
        LEGENDARY = 'Legendary'
        MYTH = 'Myth'
        ARTIFACT = 'Artifact'
        WORLD = 'World'

    class Slot(models.TextChoices):
        HEAD = 'Head'
        NECK = 'Neck'
        SHOULDERS = 'Shoulders'
        BACK = 'Back'
        CHEST = 'Chest'
        WRIST = 'Wrist'
        WAIST = 'Waist'
        UNDERPANTS = 'Underpants'
        LEGS = 'Legs'
        FEET = 'Feet'
        HAND = 'Hand'
        RING = 'Ring'
        TRINKET = 'Trinket'
        RANGED = 'Ranged'
        EARRING = 'Earring'

    SLOT_CAPACITY = {Slot.HAND: 2, Slot.RING: 10, Slot.EARRING: 2}  # every other slot holds one

    character = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=255, blank=True)
    slot = models.CharField(max_length=20, choices=Slot.choices, blank=True)
    rarity = models.CharField(max_length=20, choices=Rarity.choices, default=Rarity.COMMON)
    creator = models.CharField(max_length=255, blank=True)
    appearance = models.TextField(blank=True)
    details = models.TextField(blank=True)
    attributes = models.TextField(blank=True)
    sell_value = models.IntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['character', 'name'], name='item_once_per_character')]

    def __str__(self):
        return f'{self.name} ({self.character})'


class Relationship(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='relationships')
    npc = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='relationships')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['player', 'npc'], name='relationship_once_per_pair')]

    def __str__(self):
        return f'{self.player} and {self.npc}'


# --- How those things change ------------------------------------------------------------------

class State(models.Model):
    """The values of `subject` from `paragraph` onwards."""
    paragraph = models.ForeignKey(Paragraph, on_delete=models.CASCADE, related_name='%(class)ss')

    class Meta:
        abstract = True
        constraints = [models.UniqueConstraint(fields=['subject', 'paragraph'], name='%(class)s_once_per_paragraph')]

    def __str__(self):
        return f'{self.subject} at {self.paragraph}'


class CharacterState(State):
    subject = models.ForeignKey(Character, on_delete=models.CASCADE, related_name='states')
    information = models.TextField(blank=True)
    status = models.TextField(blank=True)
    age = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    weight = models.PositiveIntegerField(null=True, blank=True)


class PlayerState(State):
    subject = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='states')
    type = models.CharField(max_length=255, default='Character')
    job = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=255, blank=True)
    level = models.PositiveIntegerField(default=0)
    exp = models.DecimalField(max_digits=5, decimal_places=4, default=0, validators=[MinValueValidator(0), MaxValueValidator(1)])

    skill_points = models.PositiveIntegerField(default=0, help_text='Not spent yet.')

    class Meta(State.Meta):
        constraints = State.Meta.constraints + [
            models.CheckConstraint(condition=Q(exp__gte=0, exp__lt=1), name='player_exp_below_one_level'),
        ]


class StatState(State):
    subject = models.ForeignKey(Stat, on_delete=models.CASCADE, related_name='states')
    increased = models.IntegerField(default=0)
    trained = models.DecimalField(max_digits=16, decimal_places=4, default=0)
    bar = models.PositiveIntegerField(default=0)

    @property
    def total(self):
        return self.subject.base + self.increased + float(self.trained)


class SkillState(State):
    subject = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='states')
    level = models.PositiveIntegerField(default=0)
    exp = models.DecimalField(max_digits=5, decimal_places=4, default=0, validators=[MinValueValidator(0), MaxValueValidator(1)])


class QuestState(State):
    class Status(models.TextChoices):
        UNLOCKED = 'Unlocked'
        ONGOING = 'Ongoing'
        COMPLETED = 'Completed'

    subject = models.ForeignKey(Quest, on_delete=models.CASCADE, related_name='states')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNLOCKED)
    exp = models.DecimalField(max_digits=12, decimal_places=4, default=0, help_text='Expected reward, or the actual one once completed.')


class ItemState(State):
    subject = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='states')
    quantity = models.PositiveIntegerField(default=1)
    charge = models.PositiveIntegerField(default=0)
    durability = models.PositiveIntegerField(default=100)
    is_equipped = models.BooleanField(default=False)
    in_inventory = models.BooleanField(default=True)


class RelationshipState(State):
    subject = models.ForeignKey(Relationship, on_delete=models.CASCADE, related_name='states')
    score = models.IntegerField(default=0)
    description = models.TextField(blank=True)


class CurrencyState(State):
    subject = models.ForeignKey(Currency, on_delete=models.CASCADE, related_name='states')
    amount = models.DecimalField(max_digits=20, decimal_places=2, default=0)
