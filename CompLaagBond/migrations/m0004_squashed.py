# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    replaces = [('CompLaagBond', 'm0001_initial'),
                ('CompLaagBond', 'm0002_rk_result_rank'),
                ('CompLaagBond', 'm0003_logboek')]

    # dit is de eerste
    initial = True

    # volgorde afdwingen
    dependencies = [
        ('BasisTypen', 'm0064_squashed'),
        ('CompLaagRayon', 'm0005_squashed'),
        ('Functie', 'm0030_squashed'),
        ('Sporter', 'm0037_squashed'),
        ('Vereniging', 'm0006_squashed1'),
    ]

    # migratie functies
    operations = [
        migrations.CreateModel(
            name='KampBK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_afgesloten', models.BooleanField(default=False)),
                ('heeft_deelnemerslijst', models.BooleanField(default=False)),
                ('competitie', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Competitie.competitie')),
                ('functie', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Functie.functie')),
                ('matches', models.ManyToManyField(blank=True, to='Competitie.competitiematch')),
            ],
            options={
                'verbose_name': 'KampBK',
                'ordering': ['competitie__afstand'],
            },
        ),
        migrations.CreateModel(
            name='TeamBK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('volg_nr', models.PositiveSmallIntegerField(default=0)),
                ('team_naam', models.CharField(default='', max_length=50)),
                ('deelname', models.CharField(choices=[('?', 'Onbekend'), ('J', 'Bevestigd'), ('N', 'Afgemeld')],
                                              default='?', max_length=1)),
                ('is_reserve', models.BooleanField(default=False)),
                ('rk_rank', models.PositiveSmallIntegerField(default=0)),
                ('rk_score', models.PositiveSmallIntegerField(default=0)),
                ('volgorde', models.PositiveSmallIntegerField(default=0)),
                ('rank', models.PositiveSmallIntegerField(default=0)),
                ('result_rank', models.PositiveSmallIntegerField(default=0)),
                ('result_volgorde', models.PositiveSmallIntegerField(default=0)),
                ('result_teamscore', models.PositiveSmallIntegerField(default=0)),
                ('result_shootoff_str', models.CharField(blank=True, default='', max_length=20)),
                ('feitelijke_leden', models.ManyToManyField(blank=True, related_name='teambk_feitelijke_leden',
                                                            to='CompLaagRayon.deelnemerrk')),
                ('gekoppelde_leden', models.ManyToManyField(blank=True, related_name='teambk_gekoppelde_leden',
                                                            to='CompLaagRayon.deelnemerrk')),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagBond.kampbk')),
                ('team_klasse', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                  related_name='teambk_team_klasse',
                                                  to='Competitie.competitieteamklasse')),
                ('team_klasse_volgende_ronde', models.ForeignKey(blank=True, null=True,
                                                                 on_delete=models.deletion.CASCADE,
                                                                 related_name='teambk_team_klasse_volgende_ronde',
                                                                 to='Competitie.competitieteamklasse')),
                ('team_type', models.ForeignKey(null=True, on_delete=models.deletion.PROTECT,
                                                to='BasisTypen.teamtype')),
                ('vereniging', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                 to='Vereniging.vereniging')),
                ('logboek', models.TextField(blank=True)),
            ],
            options={
                'verbose_name': 'TeamBK',
                'verbose_name_plural': 'TeamsBK',
            },
        ),
        migrations.CreateModel(
            name='DeelnemerBK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('kampioen_label', models.CharField(blank=True, default='', max_length=50)),
                ('volgorde', models.PositiveSmallIntegerField(default=0)),
                ('rank', models.PositiveSmallIntegerField(default=0)),
                ('bevestiging_gevraagd_op', models.DateTimeField(blank=True, null=True)),
                ('deelname', models.CharField(choices=[('?', 'Onbekend'), ('J', 'Bevestigd'), ('N', 'Afgemeld')],
                                              default='?', max_length=1)),
                ('gemiddelde', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('gemiddelde_scores', models.CharField(blank=True, default='', max_length=24)),
                ('result_score_1', models.PositiveSmallIntegerField(default=0)),
                ('result_score_2', models.PositiveSmallIntegerField(default=0)),
                ('result_counts', models.CharField(blank=True, default='', max_length=20)),
                ('result_rank', models.PositiveSmallIntegerField(default=0)),
                ('result_volgorde', models.PositiveSmallIntegerField(default=99)),
                ('logboek', models.TextField(blank=True)),
                ('bij_vereniging', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                     to='Vereniging.vereniging')),
                ('indiv_klasse', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                   related_name='deelnemer_bk_indiv_klasse',
                                                   to='Competitie.competitieindivklasse')),
                ('indiv_klasse_volgende_ronde', models.ForeignKey(blank=True, null=True,
                                                                  on_delete=models.deletion.CASCADE,
                                                                  related_name='deelnemer_bk_indiv_klasse_volgende_ronde',
                                                                  to='Competitie.competitieindivklasse')),
                ('sporterboog', models.ForeignKey(null=True, on_delete=models.deletion.PROTECT,
                                                  to='Sporter.sporterboog')),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                           to='CompLaagBond.kampbk')),
            ],
            options={
                'verbose_name': 'DeelnemerBK',
                'verbose_name_plural': 'DeelnemersBK',
                'indexes': [models.Index(fields=['-gemiddelde'], name='CompLaagBon_gemidde_6eb15c_idx'),
                            models.Index(fields=['volgorde'], name='CompLaagBon_volgord_da3a6e_idx'),
                            models.Index(fields=['rank'], name='CompLaagBon_rank_4a0b60_idx'),
                            models.Index(fields=['volgorde', '-gemiddelde'], name='CompLaagBon_volgord_d849eb_idx')],
            },
        ),
        migrations.CreateModel(
            name='CutBK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('limiet', models.PositiveSmallIntegerField(default=24)),
                ('indiv_klasse', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                   to='Competitie.competitieindivklasse')),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                           to='CompLaagBond.kampbk')),
            ],
            options={
                'verbose_name': 'Cut BK',
                'verbose_name_plural': 'Cuts BK',
            },
        ),
    ]

# end of file
