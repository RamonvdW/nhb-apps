# -*- coding: utf-8 -*-

#  Copyright (c) 2025-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    replaces = [('GoogleDrive', 'm0001_initial'),
                ('GoogleDrive', 'm0002_code_verifier')]

    # dit is de eerste
    initial = True

    # volgorde afdwingen
    dependencies = [
        ('Account', 'm0034_squashed'),
    ]

    # migratie functies
    operations = [
        migrations.CreateModel(
            name='Token',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('when', models.DateTimeField(auto_now_add=True)),
                ('creds', models.JSONField(default=dict)),
                ('has_failed', models.BooleanField(default=False)),
                ('log', models.TextField(default='')),
            ],
            options={
                'verbose_name': 'Token',
            },
        ),
        migrations.CreateModel(
            name='Bestand',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('begin_jaar', models.SmallIntegerField(default=0)),
                ('afstand', models.PositiveSmallIntegerField(default=0)),
                ('is_teams', models.BooleanField(default=False)),
                ('is_bk', models.BooleanField(default=False)),
                ('klasse_pk', models.PositiveIntegerField(default=0)),
                ('rayon_nr', models.PositiveSmallIntegerField(default=0)),
                ('fname', models.CharField(max_length=80)),
                ('file_id', models.CharField(default='', max_length=64)),
                ('is_dirty', models.BooleanField(default=True)),
                ('log', models.TextField(blank=True, default='')),
                ('gedeeld_met', models.ManyToManyField(blank=True, to='Account.account')),
            ],
            options={
                'verbose_name': 'Bestand',
                'verbose_name_plural': 'Bestanden',
            },
        ),
        migrations.CreateModel(
            name='Transactie',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('when', models.DateTimeField(auto_now_add=True)),
                ('unieke_code', models.CharField(max_length=32)),
                ('has_been_used', models.BooleanField(default=False)),
                ('log', models.TextField(default='')),
                ('code_verifier', models.CharField(blank=True, default='', max_length=128)),
            ],
            options={
                'verbose_name': 'Transactie',
            },
        ),
    ]

# end of file
