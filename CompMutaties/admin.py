# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.contrib import admin
from Competitie.models import CompetitieTeamKlasse
from CompMutaties.models import MutatieVerzoek
from CompLaagBond.models import KampBK
from CompLaagRayon.models import KampRK
from CompLaagRegio.models import RegioComp


class MutatieVerzoekAdmin(admin.ModelAdmin):

    readonly_fields = ('mutatie', 'when', 'deelnemer_rk', 'deelnemer_bk', 'kamp_rk', 'kamp_bk', 'door')

    list_select_related = ('deelnemer_rk__kamp',
                           'deelnemer_rk__kamp__rayon',
                           'deelnemer_rk__indiv_klasse',
                           'deelnemer_rk__sporterboog__sporter',
                           'deelnemer_rk__sporterboog__boogtype',
                           'deelnemer_bk__kamp',
                           'deelnemer_bk__indiv_klasse',
                           'deelnemer_bk__sporterboog__sporter',
                           'deelnemer_bk__sporterboog__boogtype'
                           )

    list_filter = ('is_verwerkt', 'mutatie')

    def __init__(self, model, admin_site):
        super().__init__(model, admin_site)
        self.obj = None

    def get_form(self, request, obj=None, change=False, **kwargs):  # pragma: no cover
        """ initialisatie van het admin formulier
            hier "vangen" we het database object waar we mee bezig gaan
        """
        if obj:
            self.obj = obj
        return super().get_form(request, obj, change, **kwargs)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):  # pragma: no cover
        """ bepaal de relevante keuzemogelijkheden voor specifieke velden
        """
        if self.obj:
            if db_field.name == 'regiocomp':
                kwargs['queryset'] = (RegioComp
                                      .objects
                                      .select_related('regio')
                                      .filter(competitie=self.obj.competitie)
                                      .order_by('regio__regio_nr'))

            elif db_field.name == 'kamp_rk':
                # alleen laten kiezen uit de kampioenschappen van deze competitie
                kwargs['queryset'] = (KampRK
                                      .objects
                                      .select_related('rayon')
                                      .filter(competitie=self.obj.competitie)
                                      .order_by('rayon__rayon_nr'))

            elif db_field.name == 'kamp_bk':
                # alleen laten kiezen uit de kampioenschappen van deze competitie
                kwargs['queryset'] = (KampBK
                                      .objects
                                      .filter(competitie=self.obj.competitie))

            elif db_field.name in ('team_klasse',):
                # alleen laten kiezen uit de RK/BK team klassen van deze competitie
                kwargs['queryset'] = (CompetitieTeamKlasse
                                      .objects
                                      .filter(competitie=self.obj.competitie,
                                              is_voor_teams_rk_bk=True)
                                      .order_by('volgorde'))

        return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.register(MutatieVerzoek, MutatieVerzoekAdmin)

# end of file
