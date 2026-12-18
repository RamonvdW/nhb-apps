# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.urls import reverse
from django.conf import settings
from django.http import HttpResponseRedirect, Http404
from django.views.generic import TemplateView
from django.core.exceptions import PermissionDenied
from Account.models import get_account
from BasisTypen.definities import BOOGTYPE_AFKORTING2STR, GESLACHT2STR
from Functie.definities import Rol
from Functie.rol import rol_get_huidige
from Spelden.definities import (SPELD_DISCIPLINE_VELD, SPELD_DISCIPLINE_INDOOR, SPELD_DISCIPLINE_OUTDOOR,
                                SPELD_DISCIPLINE2STR)
from Spelden.models import SpeldAanvraagPrep
from Spelden.operations import get_mogelijke_spelden_wa
from Sporter.operations import get_sporter
from types import SimpleNamespace

TEMPLATE_PRESTATIESPELDEN_BESTEL_STAP3 = 'spelden/bestel_stap3.dtl'


class BestelStap3View(TemplateView):

    """ In deze view kan de geschoten afstand(en) gekozen worden
        De mogelijkheden worden gefilterd gebaseerd op de eerder ingevoerde informatie: discipline, boog, score.
    """

    # class variables shared by all instances
    template_name = TEMPLATE_PRESTATIESPELDEN_BESTEL_STAP3

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.prep: SpeldAanvraagPrep = SpeldAanvraagPrep()

    def _load_prep(self):
        if rol_get_huidige(self.request) != Rol.ROL_SPORTER:
            raise PermissionDenied('Niet ingelogd')

        if not settings.TOON_SPELDEN_BESTELLEN:
            raise Http404('Bestellen is niet mogelijk')

        account = get_account(self.request)
        sporter = get_sporter(account)
        if not sporter:                                 # pragma: no branch
            raise Http404('Onvolledig verzoek')        # pragma: no cover

        prep = SpeldAanvraagPrep.objects.filter(voor_sporter=sporter).select_related('voor_sporter').first()
        if not prep:
            raise Http404('Onvolledig verzoek (1)')

        self.prep = prep

        if not self.prep.heeft_data_stap2:
            raise Http404('Onvolledig verzoek (2)')

    def _prep_pagina(self, context, opties):
        """ herbruikbare code voor get and post handlers """

        # informatie die verzameld is in stap 1
        context['sporter_str'] = self.prep.voor_sporter.lid_nr_en_volledige_naam()
        context['discipline_str'] = SPELD_DISCIPLINE2STR[self.prep.discipline]
        context['boogtype_str'] = BOOGTYPE_AFKORTING2STR[self.prep.boog]
        context['score'] = self.prep.score
        context['wedstrijd_datum'] = self.prep.datum_wedstrijd

        if self.prep.wedstrijd:
            context['wedstrijd_titel'] = self.prep.wedstrijd.titel
            locatie = self.prep.wedstrijd.locatie
            context['wedstrijd_titel'] += ' (%s)' % locatie.plaats
        else:
            spl = self.prep.informatie_wedstrijd.split('|')
            context['wedstrijd_plaats_land'] = ", ".join(spl[:2])

        # geslacht is relevant voor de arrowhead spelden (andere scores M/V)
        # geslacht is relevant voor de ster spelden (andere scores M/V)
        # dus toon voor veld en outdoor
        if self.prep.discipline in (SPELD_DISCIPLINE_VELD, SPELD_DISCIPLINE_OUTDOOR):
            context['geslacht_str'] = GESLACHT2STR[self.prep.wedstrijd_geslacht]

        # for optie in opties:
        #     print('{optie} %s' % repr(optie))

        # filter opties
        if self.prep.discipline == SPELD_DISCIPLINE_VELD:
            aantal_doelen = [str(optie.aantal_doelen)
                             for optie in opties]
            aantal_doelen = list(set(aantal_doelen))
            aantal_doelen.sort()

            context['doelen_opties'] = filter_opties = list()
            for aantal in aantal_doelen:
                obj = SimpleNamespace(
                            afkorting=aantal,
                            id='id_' + aantal,
                            beschrijving=aantal + ' doelen',
                            actief=(str(self.prep.aantal_doelen) == aantal))
                filter_opties.append(obj)
            # for
        else:
            afstanden = [(len(optie.afstanden), optie.afstanden)
                         for optie in opties]
            afstanden = list(set(afstanden))

            if self.prep.discipline == SPELD_DISCIPLINE_INDOOR:
                afstanden.sort()                    # laagste eerst: 18m, 25m
            else:
                afstanden.sort(reverse=True)        # langste string eerst; langste afstand eerst

            context['afstanden_titel'] = 'Geschoten afstand'
            context['afstanden_opties'] = filter_opties = list()
            for _, afstand_str in afstanden:
                if ", " in afstand_str:
                    context['afstanden_titel'] = 'Geschoten afstand(en)'

                obj = SimpleNamespace(
                            afkorting=afstand_str,
                            id='id_' + afstand_str.replace(', ', '_'),      # spatie niet toegestaan
                            beschrijving=afstand_str + ' meter',
                            actief=(self.prep.afstanden == afstand_str))
                filter_opties.append(obj)

                if afstand_str in ("90, 70, 50, 30",
                                   "70, 60, 50, 30"):
                    # short metric score (50 + 30m) opvragen bij WA-1440 wedstrijd
                    context['toon_sm'] = True
                    context['score_sm'] = self.prep.score_sm
            # for

        if len(filter_opties) > 0:
            context['url_opslaan'] = reverse('Spelden:bestel-stap3')    # voor doorgave keuzes (form POST)

        context['url_stap2'] = reverse('Spelden:bestel-stap2')

        context['menu_toon_mandje'] = True

        context['kruimels'] = (
            (reverse('Spelden:begin'), 'Prestatiespelden'),
            (None, 'Bestellen stap 3'),
        )

    def get_context_data(self, **kwargs):
        """ called by the template system to get the context data for the template """
        context = super().get_context_data(**kwargs)

        self._load_prep()

        opties = get_mogelijke_spelden_wa(self.prep.discipline,
                                          self.prep.boog,
                                          self.prep.score,
                                          self.prep.wedstrijd_geslacht,
                                          self.prep.voor_sporter.geboorte_datum.year)

        self._prep_pagina(context, opties)

        return context

    def post(self, request, *args, **kwargs):
        """ deze functie wordt aangeroepen als een POST ontvangen is van het invoer formulier. """

        self._load_prep()

        opties = get_mogelijke_spelden_wa(self.prep.discipline,
                                          self.prep.boog,
                                          self.prep.score,
                                          self.prep.wedstrijd_geslacht,
                                          self.prep.voor_sporter.geboorte_datum.year)

        if self.prep.discipline == SPELD_DISCIPLINE_VELD:

            aantal_doelen = [str(optie.aantal_doelen)
                             for optie in opties]

            doelen = request.POST.get('doelen', '')[:2]          # "24" of "48"

            if doelen not in aantal_doelen:
                raise Http404('Onbekend aantal doelen')

            self.prep.aantal_doelen = doelen
            self.prep.score_sm = 0
            self.prep.heeft_data_stap3 = True
            self.prep.save(update_fields=['heeft_data_stap3', 'aantal_doelen', 'score_sm'])
            # note: aantal_pijlen wordt niet gebruikt voor veld

        else:
            afstanden = [optie.afstanden
                         for optie in opties]
            afstanden = list(set(afstanden))

            afstand = request.POST.get('afstand', '')[:15]      # "90, 70, 50, 30" = 14
            if afstand not in afstanden:
                raise Http404('Onbekende afstand')

            self.prep.afstanden = afstand

            self.prep.score_sm = 0
            if afstand in ('90, 70, 50, 30', '70, 60, 50, 30'):
                score_sm_str = request.POST.get('score_sm', '')[:3]
                if score_sm_str:
                    try:
                        score_sm = int(score_sm_str)
                    except (ValueError, TypeError):
                        raise Http404('Slechte score (1)')

                    if 0 <= score_sm <= 720:
                        self.prep.score_sm = score_sm
                    else:
                        raise Http404('Slechte score (2)')

            # zet ook meteen het aantal pijlen
            aantal_pijlen = [optie.aantal_pijlen
                             for optie in opties
                             if optie.afstanden == afstand]
            aantal_pijlen = list(set(aantal_pijlen))

            # in principe mapt elke afstand op een uniek aantal pijlen
            if len(aantal_pijlen) != 1:
                raise Http404('Kan aantal pijlen niet vaststellen (%s)' % len(aantal_pijlen))

            self.prep.aantal_pijlen = aantal_pijlen[0]

            self.prep.heeft_data_stap3 = True
            self.prep.save(update_fields=['heeft_data_stap3', 'afstanden', 'aantal_pijlen', 'score_sm'])

        url = reverse('Spelden:bestel-stap4')
        return HttpResponseRedirect(url)


# end of file
