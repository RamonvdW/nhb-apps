# -*- coding: utf-8 -*-

#  Copyright (c) 2024-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.http import Http404
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode
from django.views.generic import TemplateView
from Account.models import get_account
from Evenement.definities import EVENEMENT_BEGRENZING_STR, EVENEMENT_STATUS_GEACCEPTEERD, EVENEMENT_STATUS_GEANNULEERD
from Evenement.models import Evenement
from Functie.definities import Rol
from Functie.rol import rol_get_huidige_functie
from Kalender.definities import MAAND2URL
from datetime import timedelta


TEMPLATE_EVENEMENT_DETAILS = 'evenement/details.dtl'


class DetailsView(TemplateView):

    """ Via deze view krijgen sporters details van het evenement te zien """

    # class variables shared by all instances
    template_name = TEMPLATE_EVENEMENT_DETAILS

    def get_context_data(self, **kwargs):
        """ called by the template system to get the context data for the template """

        context = super().get_context_data(**kwargs)

        try:
            evenement_pk = str(kwargs['evenement_pk'])[:7]     # afkappen voor de veiligheid
            evenement = (Evenement
                         .objects
                         .filter(status__in=(EVENEMENT_STATUS_GEACCEPTEERD, EVENEMENT_STATUS_GEANNULEERD))
                         .select_related('organiserende_vereniging',
                                         'locatie')
                         .get(pk=evenement_pk))
        except (ValueError, Evenement.DoesNotExist):
            raise Http404('Evenement niet gevonden')

        context['evenement'] = evenement

        if evenement.status == EVENEMENT_STATUS_GEANNULEERD:
            context['is_geannuleerd'] = True
            context['kan_aanmelden'] = False
            context['is_voor_sluitingsdatum'] = False
        else:
            now_date = timezone.now().date()

            evenement.inschrijven_voor = evenement.datum - timedelta(days=evenement.inschrijven_tot)
            evenement.inschrijven_dagen = (evenement.inschrijven_voor - now_date).days
            evenement.inschrijven_let_op = (evenement.inschrijven_dagen <= 7)

            if evenement.inschrijven_dagen < -30:
                # inschrijven is niet meer relevant
                # (voorkomt overal "inschrijving gesloten")
                evenement.is_ter_info = True

            # inschrijven moet voor de sluitingsdatum
            context['is_voor_sluitingsdatum'] = (not evenement.is_ter_info) and (now_date < evenement.inschrijven_voor)

            account = get_account(self.request)
            context['kan_aanmelden'] = account.is_authenticated
            context['hint_inloggen'] = not account.is_authenticated
            context['inschrijven_anderen'] = account.is_authenticated and not account.is_gast

        zoekterm = evenement.locatie.adres
        zoekterm = zoekterm.replace('\n', ' ').replace('\r', '').replace('  ', ' ')
        if zoekterm != '' and 'volgt binnenkort' not in zoekterm.lower():
            context['url_map'] = 'https://google.nl/maps?' + urlencode({'q': zoekterm})

        # om aan te melden is een account nodig
        evenement.begrenzing_str = EVENEMENT_BEGRENZING_STR

        rol_nu, functie_nu = rol_get_huidige_functie(self.request)
        is_organiserende_hwl = (rol_nu == Rol.ROL_HWL and functie_nu.vereniging == evenement.organiserende_vereniging)
        context['is_organiserende_hwl'] = is_organiserende_hwl
        if is_organiserende_hwl:
            context['kan_aanmelden'] = False

        if context['kan_aanmelden']:
            context['menu_toon_mandje'] = True

            if context['is_voor_sluitingsdatum']:
                context['url_inschrijven_sporter'] = reverse('Evenement:inschrijven-sporter',
                                                             kwargs={'evenement_pk': evenement.pk})
                context['url_inschrijven_groepje'] = reverse('Evenement:inschrijven-groepje',
                                                             kwargs={'evenement_pk': evenement.pk})
                context['url_inschrijven_familie'] = reverse('Evenement:inschrijven-familie',
                                                             kwargs={'evenement_pk': evenement.pk})

        # inschrijf sectie (kaartjes) tonen voor dit evenement?
        context['toon_inschrijven'] = context['is_voor_sluitingsdatum'] and not is_organiserende_hwl

        url_terug = reverse('Kalender:simpel',
                            kwargs={'jaar_of_maand': 'maand',
                                    'jaar': evenement.datum.year,
                                    'maand': MAAND2URL[evenement.datum.month]})
        context['kruimels'] = (
            (url_terug, 'Kalender'),
            (None, 'Details evenement'),
        )

        return context


# end of file
