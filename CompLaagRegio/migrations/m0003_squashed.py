# -*- coding: utf-8 -*-

#  Copyright (c) 2020-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    replaces = [('CompLaagRegio', 'm0001_initial'),
                ('CompLaagRegio', 'm0002_start_week')]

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
    ]

    # migratie functies
    operations = [
        migrations.CreateModel(
            name='RegioComp',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_afgesloten', models.BooleanField(default=False)),
                ('inschrijf_methode', models.CharField(choices=[('1', 'Kies wedstrijden'),
                                                                ('2', 'Naar locatie wedstrijdklasse'),
                                                                ('3', 'Voorkeur dagdelen')],
                                                       default='2', max_length=1)),
                ('toegestane_dagdelen', models.CharField(blank=True, default='', max_length=40)),
                ('regio_organiseert_teamcompetitie', models.BooleanField(default=True)),
                ('regio_heeft_vaste_teams', models.BooleanField(default=True)),
                ('begin_fase_D', models.DateField(default='2001-01-01')),
                ('regio_team_punten_model', models.CharField(choices=[
                                                                ('2P', 'Twee punten systeem (2/1/0)'),
                                                                ('SS', 'Cumulatief: som van team totaal elke ronde'),
                                                                ('F1', 'Formule 1 systeem (10/8/6/5/4/3/2/1)')],
                                                             default='2P', max_length=2)),
                ('huidige_team_ronde', models.PositiveSmallIntegerField(default=0)),
                ('competitie', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Competitie.competitie')),
                ('functie', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Functie.functie')),
                ('regio', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Geo.regio')),
                ('start_week', models.PositiveSmallIntegerField(default=0)),
            ],
            options={
                'verbose_name': 'Regio competitie',
            },
        ),
        migrations.CreateModel(
            name='RegioDeelnemer',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('wanneer_aangemeld', models.DateField(auto_now_add=True)),
                ('ag_voor_indiv', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('ag_voor_team', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('ag_voor_team_mag_aangepast_worden', models.BooleanField(default=False)),
                ('score1', models.PositiveIntegerField(default=0)),
                ('score2', models.PositiveIntegerField(default=0)),
                ('score3', models.PositiveIntegerField(default=0)),
                ('score4', models.PositiveIntegerField(default=0)),
                ('score5', models.PositiveIntegerField(default=0)),
                ('score6', models.PositiveIntegerField(default=0)),
                ('score7', models.PositiveIntegerField(default=0)),
                ('totaal', models.PositiveIntegerField(default=0)),
                ('aantal_scores', models.PositiveSmallIntegerField(default=0)),
                ('laagste_score_nr', models.PositiveIntegerField(default=0)),
                ('gemiddelde', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('gemiddelde_begin_team_ronde', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('inschrijf_voorkeur_team', models.BooleanField(default=False)),
                ('inschrijf_voorkeur_rk_bk', models.BooleanField(default=True)),
                ('inschrijf_notitie', models.TextField(blank=True, default='')),
                ('inschrijf_voorkeur_dagdeel', models.CharField(choices=[('GN', 'Geen voorkeur'), ('AV', "'s Avonds"),
                                                                         ('MA', 'Maandag'), ('MAa', 'Maandagavond'),
                                                                         ('DI', 'Dinsdag'), ('DIa', 'Dinsdagavond'),
                                                                         ('WO', 'Woensdag'), ('WOa', 'Woensdagavond'),
                                                                         ('DO', 'Donderdag'), ('DOa', 'Donderdagavond'),
                                                                         ('VR', 'Vrijdag'), ('VRa', 'Vrijdagavond'),
                                                                         ('ZAT', 'Zaterdag'),
                                                                         ('ZAo', 'Zaterdagochtend'),
                                                                         ('ZAm', 'Zaterdagmiddag'),
                                                                         ('ZAa', 'Zaterdagavond'), ('ZON', 'Zondag'),
                                                                         ('ZOo', 'Zondagochtend'),
                                                                         ('ZOm', 'Zondagmiddag'),
                                                                         ('ZOa', 'Zondagavond'), ('WE', 'Weekend')],
                                                                default='GN', max_length=3)),
                ('logboekje', models.TextField(blank=True, default='')),
                ('aangemeld_door', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.SET_NULL,
                                                     to='Account.account')),
                ('bij_vereniging', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Vereniging.vereniging')),
                ('indiv_klasse', models.ForeignKey(on_delete=models.deletion.CASCADE,
                                                   to='Competitie.competitieindivklasse')),
                ('inschrijf_gekozen_matches', models.ManyToManyField(blank=True, to='Competitie.competitiematch')),
                ('regiocomp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRegio.regiocomp')),
                ('scores', models.ManyToManyField(blank=True, to='Score.score')),
                ('sporterboog', models.ForeignKey(null=True, on_delete=models.deletion.PROTECT,
                                                  to='Sporter.sporterboog')),
            ],
            options={
                'verbose_name': 'Deelnemer',
            },
        ),
        migrations.CreateModel(
            name='RegioRonde',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('week_nr', models.PositiveSmallIntegerField()),
                ('beschrijving', models.CharField(max_length=40)),
                ('cluster', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                              to='Geo.cluster')),
                ('matches', models.ManyToManyField(blank=True, to='Competitie.competitiematch')),
                ('regiocomp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRegio.regiocomp')),
            ],
            options={
                'verbose_name': 'Ronde',
            },
        ),
        migrations.CreateModel(
            name='RegioTeam',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('volg_nr', models.PositiveSmallIntegerField(default=0)),
                ('team_naam', models.CharField(default='', max_length=50)),
                ('aanvangsgemiddelde', models.DecimalField(decimal_places=3, default=0.0, max_digits=5)),
                ('leden', models.ManyToManyField(blank=True, to='CompLaagRegio.regiodeelnemer')),
                ('regiocomp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRegio.regiocomp')),
                ('team_klasse', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                  to='Competitie.competitieteamklasse')),
                ('team_type', models.ForeignKey(on_delete=models.deletion.PROTECT, to='BasisTypen.teamtype')),
                ('vereniging', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Vereniging.vereniging')),
            ],
            options={
                'verbose_name': 'Team',
                'ordering': ['vereniging__ver_nr', 'volg_nr'],
            },
        ),
        migrations.CreateModel(
            name='RegioRondeTeam',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ronde_nr', models.PositiveSmallIntegerField(default=0)),
                ('team_score', models.PositiveSmallIntegerField(default=0)),
                ('team_punten', models.PositiveSmallIntegerField(default=0)),
                ('logboek', models.TextField(blank=True)),
                ('deelnemers_feitelijk', models.ManyToManyField(blank=True, related_name='regiorondeteam_feitelijk',
                                                                to='CompLaagRegio.regiodeelnemer')),
                ('deelnemers_geselecteerd', models.ManyToManyField(blank=True, related_name='regiorondeteam_geselecteerd',
                                                                   to='CompLaagRegio.regiodeelnemer')),
                ('scorehist_feitelijk', models.ManyToManyField(blank=True, related_name='regiorondeteam_feitelijk',
                                                               to='Score.scorehist')),
                ('scores_feitelijk', models.ManyToManyField(blank=True, related_name='regiorondeteam_feitelijk',
                                                            to='Score.score')),
                ('team', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRegio.regioteam')),
            ],
            options={
                'verbose_name': 'Ronde team',
            },
        ),
        migrations.CreateModel(
            name='RegioPoule',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('beschrijving', models.CharField(default='', max_length=100)),
                ('regiocomp', models.ForeignKey(on_delete=models.deletion.CASCADE, to='CompLaagRegio.regiocomp')),
                ('teams', models.ManyToManyField(blank=True, to='CompLaagRegio.regioteam')),
            ],
            options={
                'verbose_name': 'Poule',
            },
        ),
        migrations.AddIndex(
            model_name='regiodeelnemer',
            index=models.Index(fields=['aantal_scores'], name='CompLaagReg_aantal__28cb85_idx'),
        ),
        migrations.AddIndex(
            model_name='regiodeelnemer',
            index=models.Index(fields=['-gemiddelde'], name='CompLaagReg_gemidde_3428f4_idx'),
        ),
        migrations.AddIndex(
            model_name='regiodeelnemer',
            index=models.Index(fields=['aantal_scores', 'regiocomp'], name='CompLaagReg_aantal__ff7116_idx'),
        ),
    ]

# end of file
