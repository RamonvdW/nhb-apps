# -*- coding: utf-8 -*-

#  Copyright (c) 2020-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models


def init_taken(apps, _):
    """ Maak de enige tabel regel aan die gebruikt wordt door het management commando regiocomp_tussenstand """
    # haal de klassen op die van toepassing zijn tijdens deze migratie
    taken_klas = apps.get_model('Competitie', 'CompetitieTaken')

    taken_klas().save()


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    replaces = [('Competitie', 'm0119_squashed'),
                ('Competitie', 'm0120_nieuwe_teams_format'),
                ('Competitie', 'm0121_team_result_shootoff'),
                ('Competitie', 'm0122_mutatie'),
                ('Competitie', 'm0123_kamp_migratie'),
                ('Competitie', 'm0124_migreer_regiocomp'),
                ('Competitie', 'm0125_mutatie_match')]

    # dit is de eerste
    initial = True

    # volgorde afdwingen
    dependencies = [
        ('Account', 'm0034_squashed'),
        ('BasisTypen', 'm0064_squashed'),
        ('Functie', 'm0030_squashed'),
        ('Geo', 'm0002_squashed'),
        ('Score', 'm0021_squashed'),
        ('Sporter', 'm0037_squashed'),
        ('Vereniging', 'm0006_squashed1'),
        ('Wedstrijden', 'm0068_squashed'),
    ]

    # migratie functies
    operations = [
        migrations.CreateModel(
            name='Competitie',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('beschrijving', models.CharField(max_length=40)),
                ('afstand', models.CharField(choices=[('18', 'Indoor'), ('25', '25m 1pijl')], max_length=2)),
                ('begin_jaar', models.PositiveSmallIntegerField()),
                ('begin_fase_C', models.DateField(default='2000-01-01')),
                ('begin_fase_D_indiv', models.DateField(default='2000-01-01')),
                ('begin_fase_F', models.DateField(default='2000-01-01')),
                ('is_afgesloten', models.BooleanField(default=False)),
                ('begin_fase_P_indiv', models.DateField(default='2000-01-01')),
                ('einde_fase_P_indiv', models.DateField(default='2000-01-01')),
                ('regiocompetitie_is_afgesloten', models.BooleanField(default=False)),
                ('rk_indiv_afgesloten', models.BooleanField(default=False)),
                ('rk_teams_afgesloten', models.BooleanField(default=False)),
                ('einde_fase_F', models.DateField(default='2000-01-01')),
                ('datum_klassengrenzen_rk_bk_teams', models.DateField(default='2000-01-01')),
                ('begin_fase_L_indiv', models.DateField(default='2000-01-01')),
                ('einde_fase_L_indiv', models.DateField(default='2000-01-01')),
                ('begin_fase_L_teams', models.DateField(default='2000-01-01')),
                ('einde_fase_L_teams', models.DateField(default='2000-01-01')),
                ('klassengrenzen_vastgesteld', models.BooleanField(default=False)),
                ('klassengrenzen_vastgesteld_rk_bk', models.BooleanField(default=False)),
                ('aantal_scores_voor_rk_deelname', models.PositiveSmallIntegerField(default=6)),
                ('rk_afgelast_bericht', models.TextField(blank=True)),
                ('rk_is_afgelast', models.BooleanField(default=False)),
                ('begin_fase_P_teams', models.DateField(default='2000-01-01')),
                ('einde_fase_P_teams', models.DateField(default='2000-01-01')),
                ('bk_indiv_klassen_zijn_samengevoegd', models.BooleanField(default=False)),
                ('bk_teams_klassen_zijn_samengevoegd', models.BooleanField(default=False)),
                ('bk_indiv_afgesloten', models.BooleanField(default=False)),
                ('bk_teams_afgesloten', models.BooleanField(default=False)),
                ('bk_afgelast_bericht', models.TextField(blank=True)),
                ('bk_is_afgelast', models.BooleanField(default=False)),
                ('boogtypen', models.ManyToManyField(to='BasisTypen.boogtype')),
                ('teamtypen', models.ManyToManyField(to='BasisTypen.teamtype')),
            ],
            options={
                'ordering': ['begin_jaar', 'afstand'],
                'verbose_name': 'Competitie',
                'verbose_name_plural': 'Competities',
            },
        ),
        migrations.CreateModel(
            name='CompetitieTeamKlasse',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('volgorde', models.PositiveIntegerField()),
                ('beschrijving', models.CharField(max_length=80)),
                ('team_afkorting', models.CharField(max_length=3)),
                ('min_ag', models.DecimalField(decimal_places=3, max_digits=5)),
                ('is_voor_teams_rk_bk', models.BooleanField(default=False)),
                ('blazoen1_regio', models.CharField(choices=[('40', '40cm'), ('60', '60cm'), ('4S', '60cm 4-spot'),
                                                             ('DT', 'Dutch Target')],
                                                    default='40', max_length=2)),
                ('blazoen2_regio', models.CharField(choices=[('40', '40cm'), ('60', '60cm'), ('4S', '60cm 4-spot'),
                                                             ('DT', 'Dutch Target')],
                                                    default='40', max_length=2)),
                ('blazoen_rk_bk', models.CharField(choices=[('40', '40cm'), ('60', '60cm'), ('4S', '60cm 4-spot'),
                                                            ('DT', 'Dutch Target')],
                                                   default='40', max_length=2)),
                ('boog_typen', models.ManyToManyField(to='BasisTypen.boogtype')),
                ('competitie', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                 to='Competitie.competitie')),
                ('team_type', models.ForeignKey(on_delete=models.deletion.PROTECT, to='BasisTypen.teamtype')),
                ('titel_bk', models.CharField(default='', max_length=30)),
                ('krijgt_scheids_rk', models.BooleanField(default=False)),
                ('krijgt_scheids_bk', models.BooleanField(default=False)),
            ],
            options={
                'verbose_name': 'Competitie team klasse',
                'verbose_name_plural': 'Competitie team klassen',
                'indexes': [models.Index(fields=['volgorde'], name='Competitie__volgord_054e8a_idx')],      # noqa
            },
        ),
        migrations.CreateModel(
            name='CompetitieIndivKlasse',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('beschrijving', models.CharField(max_length=80)),
                ('volgorde', models.PositiveIntegerField()),
                ('min_ag', models.DecimalField(decimal_places=3, max_digits=5)),
                ('is_onbekend', models.BooleanField(default=False)),
                ('is_aspirant_klasse', models.BooleanField(default=False)),
                ('is_ook_voor_rk_bk', models.BooleanField(default=False)),
                ('blazoen1_regio', models.CharField(choices=[('40', '40cm'), ('60', '60cm'), ('4S', '60cm 4-spot'),
                                                             ('DT', 'Dutch Target')],
                                                    default='40', max_length=2)),
                ('blazoen2_regio', models.CharField(choices=[('40', '40cm'), ('60', '60cm'), ('4S', '60cm 4-spot'),
                                                             ('DT', 'Dutch Target')],
                                                    default='40', max_length=2)),
                ('blazoen_rk_bk', models.CharField(choices=[('40', '40cm'), ('60', '60cm'), ('4S', '60cm 4-spot'),
                                                            ('DT', 'Dutch Target')],
                                                   default='40', max_length=2)),
                ('boogtype', models.ForeignKey(on_delete=models.deletion.PROTECT,
                                               to='BasisTypen.boogtype')),
                ('competitie', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                 to='Competitie.competitie')),
                ('leeftijdsklassen', models.ManyToManyField(to='BasisTypen.leeftijdsklasse')),
                ('titel_bk', models.CharField(default='', max_length=30)),
                ('krijgt_scheids_rk', models.BooleanField(default=False)),
                ('krijgt_scheids_bk', models.BooleanField(default=False)),
            ],
            options={
                'verbose_name': 'Competitie indiv klasse',
                'verbose_name_plural': 'Competitie indiv klassen',
                'indexes': [models.Index(fields=['volgorde'], name='Competitie__volgord_476d31_idx')],      # noqa
            },
        ),
        migrations.CreateModel(
            name='CompetitieMatch',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('competitie', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                 to='Competitie.competitie')),
                ('beschrijving', models.CharField(blank=True, max_length=100)),
                ('datum_wanneer', models.DateField()),
                ('tijd_begin_wedstrijd', models.TimeField()),
                ('indiv_klassen', models.ManyToManyField(blank=True, to='Competitie.competitieindivklasse')),
                ('locatie', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                              to='Locatie.wedstrijdlocatie')),
                ('team_klassen', models.ManyToManyField(blank=True, to='Competitie.competitieteamklasse')),
                ('uitslag', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                              to='Score.uitslag')),
                ('vereniging', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                 to='Vereniging.vereniging')),
                ('aantal_scheids', models.IntegerField(default=0)),
            ],
            options={
                'verbose_name': 'Competitie match',
                'verbose_name_plural': 'Competitie matches',
            },
        ),
        migrations.CreateModel(
            name='CompetitieMutatie',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('when', models.DateTimeField(auto_now_add=True)),
                ('mutatie', models.PositiveSmallIntegerField(default=0)),
                ('is_verwerkt', models.BooleanField(default=False)),
                ('door', models.CharField(default='', max_length=150)),
                ('cut_oud', models.PositiveSmallIntegerField(default=0)),
                ('cut_nieuw', models.PositiveSmallIntegerField(default=0)),
                # ('regiocompetitie', models.ForeignKey(blank=True, null=True,
                #                                       on_delete=models.deletion.CASCADE,
                #                                       to='Competitie.regiocompetitie')),
                # ('deelnemer', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                #                                 to='Competitie.kampioenschapsporterboog')),
                ('competitie', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                 to='Competitie.competitie')),
                # ('kampioenschap', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                #                                     to='Competitie.kampioenschap')),
                ('indiv_klasse', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                   to='Competitie.competitieindivklasse')),
                ('team_klasse', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                  to='Competitie.competitieteamklasse')),
            ],
            options={
                'verbose_name': 'Competitie mutatie',
            },
        ),
        migrations.CreateModel(
            name='CompetitieTaken',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('hoogste_scorehist', models.ForeignKey(on_delete=models.deletion.SET_NULL,
                                                        blank=True, null=True, to='Score.scorehist')),
                ('hoogste_mutatie', models.ForeignKey(on_delete=models.deletion.SET_NULL,
                                                      blank=True, null=True, to='Competitie.competitiemutatie')),
            ],
        ),
        migrations.RunPython(code=init_taken),
    ]

# end of file
