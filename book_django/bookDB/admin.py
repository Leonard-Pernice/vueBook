from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from . import models


@admin.register(models.User)
class EmailUserAdmin(UserAdmin):
    ordering = ['email']
    list_display = ['email', 'is_staff', 'date_joined']
    search_fields = ['email']
    fieldsets = [
        (None, {'fields': ['email', 'password']}),
        ('Permissions', {'fields': ['is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions']}),
    ]
    add_fieldsets = [(None, {'classes': ['wide'], 'fields': ['email', 'usable_password', 'password1', 'password2']})]


@admin.register(models.Paragraph)
class ParagraphAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'kind', 'exp']
    list_filter = ['kind', 'chapter']
    list_select_related = ['chapter__book']


admin.site.register([
    models.Book, models.Chapter, models.Character, models.Player, models.Stat, models.Skill,
    models.Quest, models.Currency, models.Achievement, models.Item, models.Relationship,
])


class StateAdmin(admin.ModelAdmin):
    list_select_related = ['subject', 'paragraph__chapter__book']
    raw_id_fields = ['subject', 'paragraph']


admin.site.register([
    models.CharacterState, models.PlayerState, models.StatState, models.SkillState,
    models.QuestState, models.ItemState, models.RelationshipState, models.CurrencyState,
], StateAdmin)
