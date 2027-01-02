# -*- coding: utf-8 -*-

#  Copyright (c) 2022-2027 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.contrib.auth.mixins import UserPassesTestMixin
from django.views.generic import TemplateView
from django.urls import reverse
from Account.models import get_account
from Bestelling.definities import BESTELLING_REGEL_CODE2STR
from Bestelling.models import Bestelling
from Functie.definities import Rol
from Functie.rol import rol_get_huidige
import datetime

TEMPLATE_BESTEL_OMZET = 'bestelling/omzet.dtl'


class BestelOmzetView(UserPassesTestMixin, TemplateView):

    """ Django class-based view voor overzicht omzet over de afgelopen maanden """

    # class variables shared by all instances
    template_name = TEMPLATE_BESTEL_OMZET
    raise_exception = True      # genereer PermissionDenied als test_func False terug geeft
    permission_denied_message = 'Geen toegang'
    exclude_ver_nr = ()
    limited = False

    def test_func(self):
        """ called by the UserPassesTestMixin to verify the user has permissions to use this view """
        rol_nu = rol_get_huidige(self.request)
        if rol_nu == Rol.ROL_BB:
            account = get_account(self.request)
            return account.is_staff
        return False

    def get_context_data(self, **kwargs):
        """ called by the template system to get the context data for the template """
        context = super().get_context_data(**kwargs)

        bestellingen = (Bestelling
                        .objects
                        .prefetch_related('regels')
                        .select_related('ontvanger__vereniging'))

        if len(self.exclude_ver_nr):
            bestellingen = bestellingen.exclude(ontvanger__vereniging__in=self.exclude_ver_nr)

        aantal = dict()         # [jaar] = integer     (aantal verkopen)
        omzet = dict()          # [jaar] = Decimal
        vers = dict()           # [jaar] = [ver_nr, ..]
        jaar_aantal = dict()    # [jaar] = integer (aantal verkopen)
        jaar_omzet = dict()     # [jaar] = Decimal
        jaar_vers = dict()      # [jaar] = [ver_nr, ..]
        jaar_code = dict()      # [(jaar, code)] = integer
        jaar_maanden = dict()   # [jaar] = [maand nr, ..]

        for bestelling in bestellingen:
            tup = (bestelling.aangemaakt.year, bestelling.aangemaakt.month)
            ver_nr = bestelling.ontvanger.vereniging.ver_nr

            if bestelling.totaal_euro > 0:
                try:
                    aantal[tup] += 1
                    omzet[tup] += bestelling.totaal_euro
                    if ver_nr not in vers[tup]:
                        vers[tup].append(ver_nr)
                except KeyError:
                    aantal[tup] = 1
                    omzet[tup] = bestelling.totaal_euro
                    vers[tup] = [ver_nr]

                jaar = bestelling.aangemaakt.year
                try:
                    jaar_aantal[jaar] += 1
                    jaar_omzet[jaar] += bestelling.totaal_euro
                    if ver_nr not in jaar_vers[jaar]:
                        jaar_vers[jaar].append(ver_nr)
                except KeyError:
                    jaar_aantal[jaar] = 1
                    jaar_omzet[jaar] = bestelling.totaal_euro
                    jaar_vers[jaar] = [ver_nr]

                for regel in bestelling.regels.all():
                    tup = (jaar, regel.code)
                    try:
                        jaar_code[tup] += 1
                    except KeyError:
                        jaar_code[tup] = 1
                # for

                maand = bestelling.aangemaakt.month
                try:
                    if maand not in jaar_maanden[jaar]:
                        jaar_maanden[jaar].append(maand)
                except KeyError:
                    jaar_maanden[jaar] = [maand]
        # for

        lijst = [(datetime.date(tup[0], tup[1], 1), aantal[tup], omzet[tup], len(vers[tup])) for tup in aantal.keys()]
        lijst.sort(reverse=True)        # nieuwste bovenaan
        context['lijst'] = lijst

        codes = list(set([code for _, code in jaar_code.keys()]))
        codes.sort()
        context['codes'] = [BESTELLING_REGEL_CODE2STR[code]
                            for code in codes]

        per_jaar = list()
        jaren = set(list(jaar_aantal.keys()) + list(jaar_omzet.keys()))
        for jaar in jaren:
            aantallen = list()
            for code in codes:
                try:
                    code_aantal = jaar_code[(jaar, code)]
                except KeyError:
                    code_aantal = '-'
                aantallen.append(code_aantal)
            # for
            tup = (jaar, len(jaar_maanden[jaar]), jaar_aantal[jaar], jaar_omzet[jaar], len(jaar_vers[jaar]), aantallen)
            per_jaar.append(tup)
        # for
        per_jaar.sort(reverse=True)        # nieuwste bovenaan
        context['per_jaar'] = per_jaar

        context['totaal_aantal'] = sum(aantal.values())
        context['totaal_omzet'] = sum(omzet.values())

        uniek_vers = list()
        for ver_nrs in vers.values():
            for ver_nr in ver_nrs:
                if ver_nr not in uniek_vers:
                    uniek_vers.append(ver_nr)
            # for
        # for
        context['totaal_vers'] = len(uniek_vers)

        context['limited'] = self.limited
        if self.limited:
            context['url_limited'] = reverse('Bestelling:omzet')
        else:
            context['url_limited'] = reverse('Bestelling:omzet-leden')

        context['kruimels'] = (
            (reverse('Bestelling:activiteit'), 'Bestellingen en Betalingen'),
            (None, 'Omzet')
        )

        return context


class BestelOmzetAllesView(BestelOmzetView):
    exclude_ver_nr = ()
    limited = False


class BestelOmzetLedenView(BestelOmzetView):
    exclude_ver_nr = (settings.WEBWINKEL_VERKOPER_VER_NR,)
    limited = True


# end of file
