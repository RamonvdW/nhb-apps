# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    replaces = [('CompLaagRayon', 'm0001_initial'),
                ('CompLaagRayon', 'm0002_cut_teams'),
                ('CompLaagRayon', 'm0003_logboek'),
                ('CompLaagRayon', 'm0004_migreer_regio')]

    # dit is de eerste
    initial = True

    # volgorde afdwingen
    dependencies = [
        ('BasisTypen', 'm0064_squashed'),
        ('Competitie', 'm0126_squashed'),
        ('CompLaagRegio', 'm0003_squashed'),
        ('Functie', 'm0030_squashed'),
        ('Geo', 'm0002_squashed'),
        ('Sporter', 'm0037_squashed'),
        ('Vereniging', 'm0006_squashed1'),
    ]

    operations = [
        migrations.CreateModel(
            name='KampRK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_afgesloten', models.BooleanField(default=False)),
                ('heeft_deelnemerslijst', models.BooleanField(default=False)),
                ('competitie', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Competitie.competitie')),
                ('functie', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Functie.functie')),
                ('matches', models.ManyToManyField(blank=True, to='Competitie.competitiematch')),
                ('rayon', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT, to='Geo.rayon')),
            ],
            options={
                'verbose_name': 'KampRK',
                'ordering': ['competitie__afstand', 'rayon__rayon_nr'],
            },
        ),
        migrations.CreateModel(
            name='DeelnemerRK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('oude_pk', models.BigIntegerField(default=0)),
                ('gemiddelde', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('gemiddelde_scores', models.CharField(blank=True, default='', max_length=24)),
                ('kampioen_label', models.CharField(blank=True, default='', max_length=50)),
                ('volgorde', models.PositiveSmallIntegerField(default=0)),
                ('rank', models.PositiveSmallIntegerField(default=0)),
                ('bevestiging_gevraagd_op', models.DateTimeField(blank=True, null=True)),
                ('deelname', models.CharField(choices=[('?', 'Onbekend'), ('J', 'Bevestigd'), ('N', 'Afgemeld')],
                                              default='?', max_length=1)),
                ('result_score_1', models.PositiveSmallIntegerField(default=0)),
                ('result_score_2', models.PositiveSmallIntegerField(default=0)),
                ('result_counts', models.CharField(blank=True, default='', max_length=20)),
                ('result_rank', models.PositiveSmallIntegerField(default=0)),
                ('result_volgorde', models.PositiveSmallIntegerField(default=99)),
                ('logboek', models.TextField(blank=True)),
                ('bij_vereniging', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                     to='Vereniging.vereniging')),
                ('indiv_klasse', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                   related_name='deelnemer_rk_indiv_klasse',
                                                   to='Competitie.competitieindivklasse')),
                ('indiv_klasse_volgende_ronde', models.ForeignKey(blank=True, null=True,
                                                                  on_delete=models.deletion.CASCADE,
                                                                  related_name='deelnemer_rk_indiv_klasse_volgende_ronde',
                                                                  to='Competitie.competitieindivklasse')),
                ('sporterboog', models.ForeignKey(null=True, on_delete=models.deletion.PROTECT,
                                                  to='Sporter.sporterboog')),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                           to='CompLaagRayon.kamprk')),
            ],
            options={
                'verbose_name': 'DeelnemerRK',
                'verbose_name_plural': 'DeelnemersRK',
            },
        ),
        migrations.CreateModel(
            name='TeamRK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('volg_nr', models.PositiveSmallIntegerField(default=0)),
                ('team_naam', models.CharField(default='', max_length=50)),
                ('deelname', models.CharField(choices=[('?', 'Onbekend'), ('J', 'Bevestigd'), ('N', 'Afgemeld')],
                                              default='?', max_length=1)),
                ('is_reserve', models.BooleanField(default=False)),
                ('aanvangsgemiddelde', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('volgorde', models.PositiveSmallIntegerField(default=0)),
                ('rank', models.PositiveSmallIntegerField(default=0)),
                ('result_rank', models.PositiveSmallIntegerField(default=0)),
                ('result_volgorde', models.PositiveSmallIntegerField(default=0)),
                ('result_teamscore', models.PositiveSmallIntegerField(default=0)),
                ('result_shootoff_str', models.CharField(blank=True, default='', max_length=20)),
                ('feitelijke_leden', models.ManyToManyField(blank=True, related_name='teamrk_feitelijke_leden',
                                                            to='CompLaagRayon.deelnemerrk')),
                ('gekoppelde_leden', models.ManyToManyField(blank=True, related_name='teamrk_gekoppelde_leden',
                                                            to='CompLaagRayon.deelnemerrk')),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRayon.kamprk')),
                ('team_klasse', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                  related_name='teamrk_team_klasse',
                                                  to='Competitie.competitieteamklasse')),
                ('team_klasse_volgende_ronde', models.ForeignKey(blank=True, null=True,
                                                                 on_delete=models.deletion.CASCADE,
                                                                 related_name='teamrk_team_klasse_volgende_ronde',
                                                                 to='Competitie.competitieteamklasse')),
                ('team_type', models.ForeignKey(null=True, on_delete=models.deletion.PROTECT,
                                                to='BasisTypen.teamtype')),
                ('tijdelijke_leden', models.ManyToManyField(blank=True, related_name='teamrk_tijdelijke_leden',
                                                            to='CompLaagRegio.regiodeelnemer')),
                ('vereniging', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                 to='Vereniging.vereniging')),
            ],
            options={
                'verbose_name': 'TeamRK',
                'verbose_name_plural': 'TeamsRK',
            },
        ),
        migrations.CreateModel(
            name='CutRK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('limiet', models.PositiveSmallIntegerField(default=24)),
                ('indiv_klasse', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                   to='Competitie.competitieindivklasse')),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRayon.kamprk')),
            ],
            options={
                'verbose_name': 'Cut RK',
                'verbose_name_plural': 'Cuts RK',
            },
        ),
        migrations.AddIndex(
            model_name='deelnemerrk',
            index=models.Index(fields=['-gemiddelde'], name='CompLaagRay_gemidde_664c17_idx'),
        ),
        migrations.AddIndex(
            model_name='deelnemerrk',
            index=models.Index(fields=['volgorde'], name='CompLaagRay_volgord_cf0c20_idx'),
        ),
        migrations.AddIndex(
            model_name='deelnemerrk',
            index=models.Index(fields=['rank'], name='CompLaagRay_rank_61f5b1_idx'),
        ),
        migrations.AddIndex(
            model_name='deelnemerrk',
            index=models.Index(fields=['volgorde', '-gemiddelde'], name='CompLaagRay_volgord_c5f6d5_idx'),
        ),
        migrations.AlterModelOptions(
            name='cutrk',
            options={'verbose_name': 'Cut RK indiv', 'verbose_name_plural': 'Cuts RK indiv'},
        ),
        migrations.CreateModel(
            name='CutTeamRK',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('limiet', models.PositiveSmallIntegerField(default=8)),
                ('kamp', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                           to='CompLaagRayon.kamprk')),
                ('team_klasse', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                  to='Competitie.competitieteamklasse')),
            ],
            options={
                'verbose_name': 'Cut RK teams',
                'verbose_name_plural': 'Cuts RK teams',
            },
        ),
        migrations.AddField(
            model_name='teamrk',
            name='logboek',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='teamrk',
            name='tijdelijke_deelnemers_regio',
            field=models.ManyToManyField(blank=True, related_name='teamrk_tijdelijk',
                                         to='CompLaagRegio.regiodeelnemer'),
        ),
        migrations.RemoveField(
            model_name='teamrk',
            name='tijdelijke_leden',
        ),
    ]

# end of file
