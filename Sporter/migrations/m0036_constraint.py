# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    # volgorde afdwingen
    dependencies = [
        ('Sporter', 'm0035_delete_speelsterkte'),
    ]

    # migratie functies
    operations = [
        migrations.AddConstraint(
            model_name='sportervoorkeuren',
            constraint=models.UniqueConstraint(fields=('id', 'sporter'), name='Geen dubbele voorkeuren'),
        ),
    ]

# end of file
