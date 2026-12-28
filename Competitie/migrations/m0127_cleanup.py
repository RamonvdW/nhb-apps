# -*- coding: utf-8 -*-

#  Copyright (c) 2020-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations


class Migration(migrations.Migration):

    # volgorde afdwingen
    dependencies = [
        ('Competitie', 'm0126_squashed'),
    ]

    # migratie fucnties
    operations = [
        migrations.RemoveField(
            model_name='competitietaken',
            name='hoogste_mutatie',
        ),
        migrations.RemoveField(
            model_name='competitietaken',
            name='hoogste_scorehist',
        ),
        migrations.DeleteModel(
            name='CompetitieMutatie',
        ),
        migrations.DeleteModel(
            name='CompetitieTaken',
        ),
    ]

# end of file
