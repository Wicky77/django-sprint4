from django.db import migrations, models


def add_initial_rules(apps, schema_editor):
    Rule = apps.get_model('pages', 'Rule')
    initial_rules = [
        ('Самовыражение', 'У наших пользователей должна быть возможность создать что-то своё, выразить себя, свои мысли и чувства.', 1),
        ('Многообразие', 'Мы уважаем и приветствуем разные мнения и культуры. Блогикум — это место, объединяющее самых разных людей. Поделитесь своим уникальным взглядом на мир.', 2),
        ('Творчество', 'Не важно, в какой области вы творите, это может быть литература, дизайн, программирование. Наши инструменты помогут вам раскрыть талант максимально просто и комфортно.', 3),
        ('Личность', 'Мы сохраним ваши сокровенные мысли в тайне. Делитесь своей информацией только с теми, кого выбрали. Как и насколько засекречивать вашу личную информацию — определяете вы и только вы.', 4),
    ]
    for title, text, order in initial_rules:
        Rule.objects.get_or_create(
            title=title,
            defaults={'text': text, 'order': order, 'is_published': True},
        )


def remove_initial_rules(apps, schema_editor):
    Rule = apps.get_model('pages', 'Rule')
    Rule.objects.filter(
        title__in=['Самовыражение', 'Многообразие', 'Творчество', 'Личность']
    ).delete()


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='Rule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200, verbose_name='Название правила')),
                ('text', models.TextField(verbose_name='Текст правила')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='Порядок отображения')),
                ('is_published', models.BooleanField(default=True, verbose_name='Опубликовано')),
            ],
            options={'verbose_name': 'правило сайта', 'verbose_name_plural': 'Правила сайта', 'ordering': ('order', 'id')},
        ),
        migrations.RunPython(add_initial_rules, remove_initial_rules),
    ]
