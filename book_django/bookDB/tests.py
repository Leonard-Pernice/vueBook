from django.core.cache import cache
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient

from . import formulas
from .models import Book, Chapter, Character, Paragraph, Player, Skill, Stat, StatState, User


def entry(kind, paragraph='', **options):
    return [{'class': kind, **options}, paragraph]


INTRODUCTION = [
    entry('characterInitialization', name='John', lastname='Brass', age='17', gender='Male', height='191', weight='80', species='Human'),
    entry('playerInitialization', name='Kale', characterName='JohnBrass', job='-', title='-', level='0', exp='0', typ='Character'),
    entry('statUnlocked', player='Kale', name='Vitality', base='50', bar='50'),
    entry('statUnlocked', player='Kale', name='Momentum', base='20', bar='20'),
    entry('statUnlocked', player='Kale', name='Charisma', base='10', bar='0', idealValue='min'),
    entry('skillUnlocked', player='Kale', modifier='Vitality', name='Bolt', level='0', exp='0', typ='Active, Ranged', ap='-5'),
    entry('currencyInitialization', player='Kale', name='Gold', amount='5'),
    entry('currencyInitialization', player='Kale', name='Silver', amount='12.50'),
]
ANNA = [
    entry('characterInitialization', name='Anna', lastname='Nord', age='20', gender='Female', species='Elf'),
    entry('playerInitialization', name='Anna', characterName='Anna Nord', level='3', exp='0.5'),
    entry('statUnlocked', player='Anna', name='Vitality', base='99', bar='99'),
    entry('relationshipInitialization', player='Kale', npc='Anna Nord', score='-30', description='Suspicious'),
]
KILL = entry('killmsg', level='0', power='10', tier='1', type='monster', content='Starved Aspen')


fast_passwords = override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])


@fast_passwords
class ApiTestCase(TestCase):
    def setUp(self):
        cache.clear()  # forget earlier login attempts
        self.owner = User.objects.create_user('kale@example.com', 'a long password')
        self.book = Book.objects.create(owner=self.owner, title='Test')
        self.client = APIClient()
        self.client.force_login(self.owner)

    def url(self, number):
        return f'/api/v1/books/{self.book.pk}/chapters/{number}/'

    def put(self, number, content, expected=200, **extra):
        response = self.client.put(self.url(number), {'content': content, **extra}, format='json')
        self.assertEqual(response.status_code, expected, response.data)
        return response.data

    def read(self, number):
        response = self.client.get(self.url(number))
        self.assertEqual(response.status_code, 200)
        return response.json()

    def final(self, number, kind):
        """Everything of one kind by name, at the end of a chapter."""
        chapter = self.read(number)
        things = {thing['id']: thing for thing in chapter['initial'][kind]}
        for position in sorted(chapter['events'], key=int):
            things.update({thing['id']: thing for thing in chapter['events'][position].get(kind, [])})
        return {(thing.get('player_id'), thing.get('name')): thing for thing in things.values()}

    def stat(self, number, player, name):
        return self.final(number, 'stats')[Player.objects.get(name=player).pk, name]


class PermissionTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        self.put(1, INTRODUCTION)

    def assert_cannot_write(self, client, status):
        book = f'/api/v1/books/{self.book.pk}/'
        for response in (
            client.put(self.url(1), {'content': ['hacked']}, format='json'),
            client.patch(self.url(1), {'title': 'hacked'}, format='json'),
            client.delete(self.url(1)),
            client.patch(book, {'title': 'hacked'}, format='json'),
            client.delete(book),
        ):
            self.assertEqual(response.status_code, status)
        self.assertEqual(client.get(self.url(1)).json()['title'], '')
        self.assertEqual(client.get(book).json()['title'], 'Test')

    def test_visitors_can_only_read(self):
        self.assert_cannot_write(APIClient(), 403)
        self.assertEqual(APIClient().post('/api/v1/books/', {'title': 'x'}).status_code, 403)

    def test_other_users_can_only_read(self):
        other = APIClient()
        other.force_login(User.objects.create_user('other@example.com', 'a long password'))
        self.assert_cannot_write(other, 403)

    def test_a_new_book_belongs_to_its_creator(self):
        response = self.client.post('/api/v1/books/', {'title': 'Second', 'owner': 999})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Book.objects.get(title='Second').owner, self.owner)

    def test_missing_things_are_not_found(self):
        self.assertEqual(self.client.get(self.url(99)).status_code, 404)
        self.assertEqual(self.client.get('/api/v1/books/999/').status_code, 404)


@fast_passwords
class AccountTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient(enforce_csrf_checks=True)
        self.client.get('/api/v1/auth/me/')
        User.objects.create_user('kale@example.com', 'a long password')

    def post(self, path, **data):
        return self.client.post(
            f'/api/v1/auth/{path}/', data, format='json', headers={'X-CSRFToken': self.client.cookies['csrftoken'].value})

    def test_log_in_and_out(self):
        response = self.post('login', email='Kale@Example.com', password='a long password')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.cookies['sessionid']['httponly'])
        self.assertEqual(self.client.get('/api/v1/auth/me/').json()['user']['email'], 'kale@example.com')
        self.assertEqual(self.post('logout').status_code, 204)
        self.assertIsNone(self.client.get('/api/v1/auth/me/').json()['user'])

    def test_wrong_password(self):
        response = self.post('login', email='kale@example.com', password='wrong')
        self.assertEqual(response.status_code, 400)
        self.assertIn('wrong', str(response.data))

    def test_login_needs_the_csrf_token(self):
        data = {'email': 'kale@example.com', 'password': 'a long password'}
        self.assertEqual(self.client.post('/api/v1/auth/login/', data, format='json').status_code, 403)

    def test_login_attempts_are_limited(self):
        codes = [self.post('login', email='kale@example.com', password='wrong').status_code for _ in range(11)]
        self.assertEqual(codes, [400] * 10 + [429])

    def test_sign_up(self):
        self.assertEqual(self.post('signup', email='new@example.com', password='another long one').status_code, 201)
        self.assertEqual(self.client.get('/api/v1/auth/me/').json()['user']['email'], 'new@example.com')

    def test_sign_up_refuses_weak_passwords_and_taken_addresses(self):
        self.assertIn('password', self.post('signup', email='new@example.com', password='12345').data)
        self.assertIn('email', self.post('signup', email='KALE@example.com', password='another long one').data)


class ImportTests(ApiTestCase):
    def test_text_comes_before_its_event_and_is_never_dropped(self):
        self.put(1, INTRODUCTION + [[{}, 'Once upon a time'], [KILL[0], 'The beast falls.'], 'The end'])
        visible = [(p['kind'], p['text']) for p in self.read(1)['paragraphs'] if p['text']]
        self.assertEqual([kind for kind, _ in visible], ['text', 'text', 'monster', 'levelup', 'text'])
        self.assertEqual(visible[1][1], 'The beast falls.')
        self.assertEqual(visible[2][1], 'Starved Aspen')

    def test_next_chapter_continues_without_copies(self):
        self.put(1, INTRODUCTION + ANNA)
        before = Stat.objects.count(), Player.objects.count(), StatState.objects.count()
        self.put(2, ['A new day'])
        self.assertEqual((Stat.objects.count(), Player.objects.count(), StatState.objects.count()), before)
        initial = self.read(2)['initial']
        self.assertEqual({kind: len(things) for kind, things in initial.items()}, {
            'characters': 2, 'players': 2, 'stats': 4, 'skills': 1, 'quests': 0, 'items': 0,
            'relationships': 1, 'currencies': 2, 'achievements': 0})
        self.assertEqual(self.stat(2, 'Kale', 'Vitality')['base'], 50)
        self.assertEqual(self.stat(2, 'Anna', 'Vitality')['base'], 99)
        self.assertEqual(self.stat(2, 'Kale', 'Charisma')['ideal'], 'min')

    def test_later_chapters_do_not_change_earlier_ones(self):
        self.put(1, INTRODUCTION)
        self.put(2, [entry('characterInitialization', name='John', lastname='Brass', age='18', gender='Male')])
        self.assertEqual(self.final(1, 'characters')[None, 'John']['age'], 17)
        self.assertEqual(self.final(2, 'characters')[None, 'John']['age'], 18)

    def test_reimport_recalculates_later_chapters(self):
        self.put(1, INTRODUCTION)
        self.put(2, [entry('dmgtaken', dmg='-20')])
        self.assertEqual(self.stat(2, 'Kale', 'Vitality')['bar'], 30)
        self.put(1, INTRODUCTION + [entry('dmgtaken', dmg='-10')])
        self.assertEqual(self.stat(1, 'Kale', 'Vitality')['bar'], 40)
        self.assertEqual(self.stat(2, 'Kale', 'Vitality')['bar'], 20)
        self.assertEqual(Stat.objects.count(), 3)

    def test_a_faulty_file_changes_nothing(self):
        self.put(1, INTRODUCTION)
        paragraphs = list(Paragraph.objects.values_list('pk', flat=True))
        error = self.put(1, INTRODUCTION + [entry('apUsed', skill='Unknown', ap='-5')], expected=400)
        self.assertIn('Chapter 1, entry 9', str(error))
        self.assertIn('Unknown', str(error))
        self.assertEqual(list(Paragraph.objects.values_list('pk', flat=True)), paragraphs)

    def test_a_chapter_that_others_need_cannot_be_deleted(self):
        self.put(1, INTRODUCTION)
        self.put(2, [entry('dmgtaken', dmg='-20')])
        self.assertEqual(self.client.delete(self.url(1)).status_code, 400)
        self.assertEqual(Chapter.objects.count(), 2)
        self.assertEqual(self.client.delete(self.url(2)).status_code, 204)
        self.assertEqual(self.client.delete(self.url(1)).status_code, 204)
        self.assertEqual(Character.objects.count(), 0)

    def test_invalid_files_are_refused(self):
        for content in ([], 'text', [[1, 2]], [['a']]):
            self.put(1, content, expected=400)

    def test_level_up_moves_bars_to_their_ideal(self):
        self.put(1, INTRODUCTION + [entry('dmgtaken', dmg='-20'), entry('stim', dmg='5'), KILL])
        player = self.final(1, 'players')[None, 'Kale']
        self.assertEqual((player['level'], player['exp']), (1, 0))
        self.assertEqual(self.stat(1, 'Kale', 'Vitality')['bar'], 50)
        self.assertEqual(self.stat(1, 'Kale', 'Charisma')['bar'], 0)

    def test_using_a_skill_costs_points_and_trains(self):
        self.put(1, INTRODUCTION + [entry('apUsed', skill='bolt', ap='-5')])
        momentum, vitality = self.stat(1, 'Kale', 'Momentum'), self.stat(1, 'Kale', 'Vitality')
        self.assertEqual(momentum['bar'], 15)
        self.assertGreater(momentum['trained'], 0)
        self.assertGreater(vitality['trained'], 0)
        self.assertEqual(vitality['bar'], 50)
        self.assertGreater(list(self.final(1, 'skills').values())[0]['exp'], 0)

    def test_skill_trains_once_when_it_is_paid_with_its_own_stat(self):
        own = entry('skillUnlocked', player='Kale', modifier='Momentum', name='Dash', ap='-5')
        self.put(1, INTRODUCTION + [own, entry('apUsed', skill='Dash', ap='-5')])
        self.assertEqual(Skill.objects.count(), 2)
        expected = round(formulas.trained_level(20, -5, 20) - 20, 4)
        self.assertAlmostEqual(self.stat(1, 'Kale', 'Momentum')['trained'], expected)

    def test_events_affect_the_named_player(self):
        self.put(1, INTRODUCTION + ANNA + [entry('dmgtaken', dmg='-9', character='Anna')])
        self.assertEqual(self.stat(1, 'Anna', 'Vitality')['bar'], 90)
        self.assertEqual(self.stat(1, 'Kale', 'Vitality')['bar'], 50)

    def test_main_player_can_be_chosen_per_chapter(self):
        self.put(1, INTRODUCTION + ANNA)
        self.put(2, [entry('dmgtaken', dmg='-9')], player='Anna')
        self.assertEqual(self.read(1)['main_player'], Player.objects.get(name='Kale').pk)
        self.assertEqual(self.read(2)['main_player'], Player.objects.get(name='Anna').pk)
        self.assertEqual(self.stat(2, 'Anna', 'Vitality')['bar'], 90)

    def test_spending_stat_points(self):
        self.put(1, INTRODUCTION + [entry('statSpent', vit='2', Momentum='1')])
        self.assertEqual(self.stat(1, 'Kale', 'Vitality')['increased'], 2)
        self.assertEqual(self.stat(1, 'Kale', 'Momentum')['bar'], 21)

    def test_quest_and_achievement(self):
        self.put(1, INTRODUCTION + [
            KILL,
            entry('questUnlocked', player='Kale', name='Aspen!', tier='1', difficulty='9', reward='Loot'),
            entry('killmsg', type='achievement', achievement='First blood', tier='0', reward='Glory'),
        ])
        quest = list(self.final(1, 'quests').values())[0]
        self.assertEqual((quest['status'], quest['exp']), ('Unlocked', 0.6))
        self.put(2, [entry('killmsg', type='quest', quest='Aspen!')])
        quest = list(self.final(2, 'quests').values())[0]
        self.assertEqual((quest['status'], quest['reward']), ('Completed', 'Loot'))
        self.assertEqual(self.read(2)['initial']['achievements'][0]['exp'], 0.125)

    def test_items(self):
        sword = {'name': 'Sword', 'slot': 'hand', 'rarity': 'Rare', 'belongsTo': 'John Brass'}
        self.put(1, INTRODUCTION + [entry('itemInitialization', **sword, isEquipped='True')])
        self.put(2, [entry('itemInitialization', **sword, quantity='0')])
        first, second = (list(self.final(number, 'items').values()) for number in (1, 2))
        self.assertEqual((first[0]['is_equipped'], first[0]['in_inventory']), (True, False))
        self.assertEqual((second[0]['is_equipped'], second[0]['in_inventory']), (False, False))
        self.assertEqual(len(second), 1)
        self.assertIn('rarity', str(self.put(3, [entry('itemInitialization', name='Cup', rarity='Shiny')], expected=400)))

    def test_slots_have_limited_space(self):
        hats = [entry('itemInitialization', name=name, slot='Head', isEquipped='True') for name in ('Hat', 'Helmet')]
        self.put(1, INTRODUCTION + hats[:1])
        self.assertIn('already holds Hat', str(self.put(1, INTRODUCTION + hats, expected=400)))

    def test_reading_takes_a_fixed_number_of_queries(self):
        self.put(1, INTRODUCTION + [entry('dmgtaken', 'Ouch', dmg='-1') for _ in range(300)])
        self.put(2, [entry('dmgtaken', 'Ouch', dmg='-1') for _ in range(300)])
        with self.assertNumQueries(22):
            self.read(2)


class FormulaTests(SimpleTestCase):
    def test_exp(self):
        self.assertEqual(formulas.exp_reward('monster', 0, 1), 1)
        self.assertEqual(formulas.exp_reward('achievement', 1, 0), 0.125)
        self.assertEqual(formulas.exp_reward('quest', 3, 2, difficulty=3), 1)
        self.assertEqual(formulas.exp_reward('monster', 5, 2, power=10), 0)

    def test_training(self):
        self.assertEqual(formulas.trained_level(10, 5, 50), 10)
        self.assertEqual(formulas.trained_level(0, -5, 0), 0)
        self.assertGreater(formulas.trained_level(10, -5, 50), 10)

    def test_level_up_text(self):
        self.assertEqual(formulas.level_up_text(0, 1), '+1 Stat Points\n+1 Skill Point')
        self.assertIn('+1 Paragon Point', formulas.level_up_text(9, 10))
