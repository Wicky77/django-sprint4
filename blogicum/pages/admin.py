from django.contrib import admin

from .models import Rule


@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'order', 'is_published')
    list_filter = ('is_published',)
    search_fields = ('title', 'text')
    list_editable = ('order', 'is_published')
