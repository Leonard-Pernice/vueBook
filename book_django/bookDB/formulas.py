"""The rules of the game: how experience, levels and training work. 1 exp is one full level."""
import math


def exp_reward(kind, level, tier, difficulty=0, power=0):
    """Exp for a kill, achievement or quest, for a player of the given level."""
    if level == 0:
        return 1.0
    if kind == 'monster':
        if tier != 1:
            return 0.0
        return (power * 3 / (math.sqrt(level) + 10) + 6) ** 6 / (level * 2) ** 2 / 900000
    if tier == 0:
        return 0.125 if level == 1 else 0.5 / level ** 2
    if tier == 1:
        return difficulty ** 2 / level / 135
    return difficulty ** 2 / level ** 2


def trained_level(level, change, stat_total):
    """The level of a stat or skill after `change` points of a bar were spent (negative) on it."""
    if change >= 0 or stat_total <= 0:
        return level
    cost = -change
    share = cost / stat_total
    reward = 100 * (cost * 3 / (level ** 0.1 + 5) + 0.1) ** 2.1 / ((level + 1) * 2) ** 2 / 10
    return level + reward / (1 + reward) * share + math.log10(level + 2) * share / (1 + level)


def stat_points(level):
    """Stat points gained on reaching a level."""
    return math.floor(level + math.floor(level / 10) ** math.log(level * 2) + 0.5)


def skill_points(level):
    """Skill points gained on reaching a level."""
    return 1 if level == 1 else 0


def level_up_text(old_level, new_level):
    gained = range(old_level + 1, new_level + 1)
    lines = [f'+{sum(stat_points(level) for level in gained)} Stat Points']
    points = sum(skill_points(level) for level in gained)
    if points:
        lines.append(f'+{points} Skill Point' + ('s' if points > 1 else ''))
    if 10 in gained:
        lines.append('Paragon System Unlocked!')
    paragon = sum(level >= 10 for level in gained)
    if paragon:
        lines.append(f'+{paragon} Paragon Point' + ('s' if paragon > 1 else ''))
    return '\n'.join(lines)
