# -*- coding: utf-8 -*-

#  Copyright (c) 2022-2027 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.utils import timezone
from django.db.models.query_utils import Q
from django.contrib.auth.mixins import UserPassesTestMixin
from django.views.generic import TemplateView
from django.urls import reverse
from Account.models import get_account
from Bestelling.definities import (BESTELLING_STATUS_NIEUW, BESTELLING_STATUS_BETALING_ACTIEF,
                                   BESTELLING_STATUS_GEANNULEERD, BESTELLING_STATUS_MISLUKT, BESTELLING_STATUS2STR,
                                   BESTELLING_KORT_BREAK,
                                   BESTELLING_REGEL_CODE_WEBWINKEL, BESTELLING_REGEL_CODE_WEDSTRIJD,
                                   BESTELLING_REGEL_CODE_OPLEIDING, BESTELLING_REGEL_CODE_EVENEMENT,
                                   BESTELLING_REGEL_CODE_SPELD)
from Bestelling.forms import ZoekBestellingForm
from Bestelling.models import Bestelling
from Betaal.definities import TRANSACTIE_TYPE_MOLLIE_PAYMENT
from Betaal.format import format_bedrag_euro
from Functie.definities import Rol
from Functie.rol import rol_get_huidige
import datetime

TEMPLATE_BESTEL_ACTIVITEIT = 'bestelling/activiteit.dtl'


class BestelActiviteitView(UserPassesTestMixin, TemplateView):

    """ Django class-based view voor de activiteiten van de gebruikers """

    # class variables shared by all instances
    template_name = TEMPLATE_BESTEL_ACTIVITEIT
    raise_exception = True      # genereer PermissionDenied als test_func False terug geeft
    permission_denied_message = 'Geen toegang'

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.rol_nu = None
        self.is_staff = False

    def test_func(self):
        """ called by the UserPassesTestMixin to verify the user has permissions to use this view """
        self.rol_nu = rol_get_huidige(self.request)
        if self.rol_nu == Rol.ROL_BB:
            self.is_staff = get_account(self.request).is_staff
        return self.rol_nu in (Rol.ROL_BB, Rol.ROL_MWW, Rol.ROL_MO, Rol.ROL_MWZ)

    @staticmethod
    def _selecteer_bestellingen(context, form, zoekterm: str):
        if len(zoekterm) >= 2:  # minimaal twee cijfers/tekens van de naam/nummer
            try:
                # strip "MH-"
                zoekterm = zoekterm.strip()
                if zoekterm[:3].upper() == 'MH-':
                    zoekterm = zoekterm[3:]

                nr = int(zoekterm[:7])      # afkappen voor de veiligheid (bestel_nr = 7 pos)
                bestellingen = (Bestelling
                                .objects
                                .select_related('account',
                                                'ontvanger',
                                                'ontvanger__vereniging')
                                .prefetch_related('transacties',
                                                  'regels')
                                .filter(Q(bestel_nr=nr) |
                                        Q(account__username=nr) |
                                        Q(ontvanger__vereniging__ver_nr=nr) |
                                        Q(regels__korte_beschrijving__icontains=str(nr)))
                                .order_by('-aangemaakt',                # recent aangemaakt eerst
                                          'pk')
                                .distinct('aangemaakt', 'pk'))          # voorkom dupes
            except ValueError:
                if zoekterm == "**":
                    bestellingen = (Bestelling
                                    .objects
                                    .select_related('account',
                                                    'ontvanger',
                                                    'ontvanger__vereniging')
                                    .prefetch_related('transacties',
                                                      'regels')
                                    .filter(status__in=(BESTELLING_STATUS_NIEUW,
                                                        BESTELLING_STATUS_BETALING_ACTIEF,
                                                        BESTELLING_STATUS_MISLUKT))
                                    .order_by('-bestel_nr'))        # nieuwste eerst
                    context['zoekt_status'] = True
                else:
                    bestellingen = (Bestelling
                                    .objects
                                    .select_related('account',
                                                    'ontvanger',
                                                    'ontvanger__vereniging')
                                    .prefetch_related('transacties',
                                                      'regels')
                                    .filter(Q(account__unaccented_naam__icontains=zoekterm) |
                                            Q(ontvanger__vereniging__naam__icontains=zoekterm) |
                                            Q(regels__korte_beschrijving__icontains=zoekterm) |
                                            Q(transacties__payment_id=zoekterm))
                                    .order_by('-bestel_nr')         # nieuwste eerst
                                    .distinct('bestel_nr'))         # voorkom dupes
        else:
            # toon de nieuwste bestellingen
            context['nieuwste'] = True
            bestellingen = (Bestelling
                            .objects
                            .select_related('account',
                                            'ontvanger',
                                            'ontvanger__vereniging')
                            .prefetch_related('regels')
                            .order_by('-bestel_nr'))        # nieuwste eerst

        if form.is_bound:
            if not form.cleaned_data['webwinkel']:
                # vinkje is niet gezet, dus webwinkel producten zijn niet gewenst
                bestellingen = bestellingen.exclude(regels__code=BESTELLING_REGEL_CODE_WEBWINKEL)

            if not form.cleaned_data['wedstrijden']:
                # vinkje is niet gezet, dus wedstrijd bestellingen zijn niet gewenst
                bestellingen = bestellingen.exclude(regels__code=BESTELLING_REGEL_CODE_WEDSTRIJD)

            if not form.cleaned_data['evenementen']:
                # vinkje is niet gezet, dus evenement bestellingen zijn niet gewenst
                bestellingen = bestellingen.exclude(regels__code=BESTELLING_REGEL_CODE_EVENEMENT)

            if not form.cleaned_data['opleidingen']:
                # vinkje is niet gezet, dus opleidingen bestellingen zijn niet gewenst
                bestellingen = bestellingen.exclude(regels__code=BESTELLING_REGEL_CODE_OPLEIDING)

            if not form.cleaned_data['spelden']:
                # vinkje is niet gezet, dus bestellingen van spelden zijn niet gewenst
                bestellingen = bestellingen.exclude(regels__code=BESTELLING_REGEL_CODE_SPELD)

            if not form.cleaned_data['gratis']:
                # vinkje is niet gezet, dus gratis bestellingen zijn niet gewenst
                bestellingen = bestellingen.exclude(totaal_euro__lt=0.001)

        return bestellingen

    @staticmethod
    def _bestellingen_aankleden(bestellingen):
        for bestelling in bestellingen:
            bestelling.bestel_nr_str = bestelling.mh_bestel_nr()
            bestelling.ver_nr_str = str(bestelling.ontvanger.vereniging.ver_nr)
            bestelling.ver_naam = bestelling.ontvanger.vereniging.naam
            bestelling.status_str = BESTELLING_STATUS2STR[bestelling.status]

            bestelling.regels_list = bestelling.regels.all()

            aantal_wedstrijd = 0
            aantal_webwinkel = 0
            aantal_evenement = 0
            aantal_opleiding = 0
            aantal_spelden = 0
            laatste_wedstrijd_beschrijving = ''
            laatste_evenement_beschrijving = ''
            laatste_opleiding_beschrijving = ''

            for regel in bestelling.regels_list:
                regel.bedrag_euro_str = format_bedrag_euro(regel.bedrag_euro)

                regel.korte_beschrijving_lst = regel.korte_beschrijving.split(BESTELLING_KORT_BREAK)

                if regel.code == BESTELLING_REGEL_CODE_WEDSTRIJD:
                    aantal_wedstrijd += 1
                    laatste_wedstrijd_beschrijving = regel.korte_beschrijving_lst[0]

                elif regel.code == BESTELLING_REGEL_CODE_WEBWINKEL:
                    aantal_webwinkel += 1

                elif regel.code == BESTELLING_REGEL_CODE_SPELD:
                    aantal_spelden += 1

                elif regel.code == BESTELLING_REGEL_CODE_EVENEMENT:
                    aantal_evenement += 1
                    laatste_evenement_beschrijving = regel.korte_beschrijving_lst[0]

                elif regel.code == BESTELLING_REGEL_CODE_OPLEIDING:
                    aantal_opleiding += 1
                    laatste_opleiding_beschrijving = regel.korte_beschrijving_lst[0]

                else:
                    regel.geen_beschrijving = True
            # for

            beschrijvingen = list()
            if aantal_webwinkel:
                beschrijvingen.append('%sx webwinkel' % aantal_webwinkel)
            if aantal_spelden:
                beschrijvingen.append('%sx prestatiespeld' % aantal_spelden)
            if aantal_wedstrijd:
                beschrijvingen.append('%sx %s' % (aantal_wedstrijd, laatste_wedstrijd_beschrijving))
            if aantal_evenement:
                beschrijvingen.append('%sx %s' % (aantal_evenement, laatste_evenement_beschrijving))
            if aantal_opleiding:
                beschrijvingen.append('%sx %s' % (aantal_opleiding, laatste_opleiding_beschrijving))

            if len(beschrijvingen):
                bestelling.beschrijving_kort = " + ".join(beschrijvingen)
            else:
                if bestelling.status == BESTELLING_STATUS_GEANNULEERD:
                    bestelling.beschrijving_kort = "Geannuleerd"
                else:
                    bestelling.beschrijving_kort = "?"

            bestelling.trans_list = list()
            transactie_mollie = None
            for transactie in bestelling.transacties.order_by('when'):     # oudste eerst

                if transactie.transactie_type == TRANSACTIE_TYPE_MOLLIE_PAYMENT:
                    # alleen de laatste tonen
                    transactie_mollie = transactie
                else:
                    bestelling.trans_list.append(('Transactie', transactie))
            # for

            if transactie_mollie:
                bestelling.trans_list.append(('Mollie status', transactie_mollie))
        # for

    def get_context_data(self, **kwargs):
        """ called by the template system to get the context data for the template """
        context = super().get_context_data(**kwargs)

        # zoekformulier
        context['zoek_url'] = reverse('Bestelling:activiteit')
        if len(self.request.GET.keys()) == 0:
            # no query parameters
            form = ZoekBestellingForm(initial={'webwinkel': True,
                                               'wedstrijden': True,
                                               'evenementen': True,
                                               'opleidingen': True,
                                               'spelden': True,
                                               'gratis': True})
        else:
            form = ZoekBestellingForm(self.request.GET)
            form.full_clean()   # vult form.cleaned_data
        context['zoekform'] = form

        if form.is_bound:
            try:
                zoekterm = form.cleaned_data['zoekterm']
            except KeyError:
                # hier komen we als het form field niet valide was, bijvoorbeeld veel te lang
                zoekterm = ""
        else:
            zoekterm = ""
        context['zoekterm'] = zoekterm

        # bepaal het aantal bestellingen sinds het begin van de maand
        # toon de voorgaande maand, totdat er een bestelling is in de nieuwe maand
        bestelling = Bestelling.objects.order_by('-aangemaakt').first()
        if bestelling:
            now = bestelling.aangemaakt
        else:
            now = timezone.now()
        context['begin_maand'] = datetime.date(day=1, month=now.month, year=now.year)
        begin_maand = datetime.datetime(day=1, month=now.month, year=now.year)
        begin_maand = timezone.make_aware(begin_maand)

        bestellingen = self._selecteer_bestellingen(context, form, zoekterm)
        qset = bestellingen.filter(aangemaakt__gte=begin_maand)

        count_evenement = 0
        count_webwinkel = 0
        for bestelling in qset:
            heeft_evenement = False
            heeft_webwinkel = False

            for code in bestelling.regels.values_list('code', flat=True):
                heeft_webwinkel |= code in (BESTELLING_REGEL_CODE_WEBWINKEL,
                                            BESTELLING_REGEL_CODE_SPELD)

                heeft_evenement |= code in (BESTELLING_REGEL_CODE_WEDSTRIJD,
                                            BESTELLING_REGEL_CODE_EVENEMENT,
                                            BESTELLING_REGEL_CODE_OPLEIDING)
            # for

            if heeft_evenement:
                count_evenement += 1
            if heeft_webwinkel:
                count_webwinkel += 1
        # for
        context['aantal_bestellingen_webwinkel'] = count_webwinkel
        context['aantal_bestellingen_evenement'] = count_evenement

        pks = qset.values_list('pk', flat=True)
        verkopers = Bestelling.objects.filter(pk__in=pks).order_by('ontvanger').distinct('ontvanger')
        context['aantal_verkopers'] = verkopers.count()
        # for verkoper in verkopers:
        #     print(verkoper.ontvanger)

        # details toevoegen voor de eerste 50 bestellingen deze maand
        bestellingen = list(bestellingen[:50])
        context['bestellingen'] = bestellingen

        self._bestellingen_aankleden(bestellingen)

        if self.is_staff:
            context['url_omzet'] = reverse('Bestelling:omzet')

        if self.rol_nu == Rol.ROL_MWW:
            context['kruimels'] = (
                (reverse('Webwinkel:manager'), 'Webwinkel'),
                (None, 'Bestellingen en Betalingen'),
            )
        else:
            context['kruimels'] = (
                (None, 'Bestellingen en Betalingen'),
            )

        return context


# end of file
