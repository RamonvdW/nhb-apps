# -*- coding: utf-8 -*-

#  Copyright (c) 2021-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models
from django.conf import settings


def maak_sec_ver_extern(apps, _):
    """ maak de secretaris aan voor de vereniging voor externe leden (gastaccounts) """

    # haal de klassen op die van toepassing zijn tijdens deze migratie
    ver_klas = apps.get_model('Vereniging', 'Vereniging')
    sec_klas = apps.get_model('Secretaris', 'Secretaris')

    # maak de vereniging voor externe leden aan
    ver = ver_klas.objects.get(ver_nr=settings.EXTERN_VER_NR)

    # maak de Secretaris administratie aan voor deze vereniging
    sec_klas(vereniging=ver).save()



class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    # dit is de eerste
    initial = True

    # volgorde afdwingen
    dependencies = [
        ('Sporter', 'm0037_squashed'),
        ('Registreer', 'm0005_squashed'),       # maakt vereniging 8000 aan
        ('Vereniging', 'm0006_squashed1'),
    ]

    # migratie functies
    operations = [
        migrations.CreateModel(
            name='Secretaris',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('sporters', models.ManyToManyField(blank=True, to='Sporter.sporter')),
                ('vereniging', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Vereniging.vereniging')),
            ],
            options={
                'verbose_name': 'Secretaris',
                'verbose_name_plural': 'Secretaris',
            },
        ),
        migrations.RunPython(maak_sec_ver_extern),
    ]

# end of file
