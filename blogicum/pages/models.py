from django.db import models


class Rule(models.Model):
    title = models.CharField('Название правила', max_length=200)
    text = models.TextField('Текст правила')
    order = models.PositiveIntegerField('Порядок отображения', default=0)
    is_published = models.BooleanField('Опубликовано', default=True)

    class Meta:
        verbose_name = 'правило сайта'
        verbose_name_plural = 'Правила сайта'
        ordering = ('order', 'id')

    def __str__(self):
        return self.title
