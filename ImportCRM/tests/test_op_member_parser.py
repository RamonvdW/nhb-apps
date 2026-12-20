# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from Geo.models import Regio
from ImportCRM.operations import ImportCrmVerenigingen
from ImportCRM.operations.member_parser import MemberParser, SoortLid, get_vereniging_str
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Sporter.models import Sporter, SporterVoorkeuren
from Vereniging.models import Vereniging
import datetime


class TestImportCRMOpMemberParser(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module member_parser """

    def setUp(self):
        """ initialisatie van de test case """

        # maak een test vereniging
        ver1 = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))
        self.ver = ver1

        Vereniging.objects.create(
                        ver_nr=1001,
                        naam="Tweede Club",
                        regio=Regio.objects.get(pk=111))

        self.ref_ver = ImportCrmVerenigingen(OutputBuffer(), dryrun=True)
        # referenties zijn niet nodig

        # self.stdout wordt gebruikt door _out_func
        self.stdout = OutputBuffer()

    def _out_func(self, msg):
        self.stdout.write('[TEST] ' + msg)

    def test_verwerk(self):
        lidmaatschap_jaar = timezone.now().year

        # leeg / fouten
        member = {
            'name': 'test',
            'prefix': '',
            'first_name': '',
            'initials': '',
            'gender': '',
            'phone_mobile': None,
            'phone_private': None,
            'phone_business': None,
            'birthplace': None,
            'birthday': '1972-01-40',       # bad
            'para_code': None,
            'postal_code': '',
            'address': '',
            'iso_abbr': '',
            'location': '',
            'wa_id': None,
            'email': '',
            'member_from': '',
        }

        sporter = Sporter()
        is_nieuw = True
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func,
                    verbose=True)       # nodig voor "geen valide email" melding

        parser.verwerk()

        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(parser.moet_opslaan)
        self.assertFalse(parser.data_is_valid)

        # print(self.stdout.getvalue())
        self.assertTrue("] Lid None heeft geen valide e-mail ()" in self.stdout.getvalue())
        self.assertTrue("] Lid None heeft geen voornaam of initialen" in self.stdout.getvalue())
        self.assertTrue("] Lid None heeft onbekend geslacht:  (moet zijn: M, F, V of X)" in self.stdout.getvalue())
        self.assertTrue("] Lid None heeft geen valide geboortedatum: '1972-01-40'" in self.stdout.getvalue())
        self.stdout = OutputBuffer()

        # 1e variaties
        member = {
            'name': 'Ijsjes',
            'prefix': 'Van de',
            'first_name': '',
            'initials': 'M.',
            'gender': 'M',
            'phone_mobile': None,
            'phone_private': '1234',
            'phone_business': None,
            'birthplace': 'Ijspegel',           # wordt IJspegel
            'birthday': '1972-01-01',
            'para_code': 'test',
            'postal_code': '',
            'address': '',
            'iso_abbr': 'NL',
            'location': '',
            'wa_id': '1234',
            'email': 'user#test.not',           # bad
            'member_from': '2000-01-01',
        }

        sporter = Sporter.objects.create(lid_nr=1, geboorte_datum='1900-01-01', sinds_datum='1900-01-01')
        sporter.refresh_from_db()       # datums strings omgezet naar echte datums
        is_nieuw = False
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)

        parser.verwerk()
        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 1 achternaam correctie nodig: 'Ijsjes' --> 'IJsjes'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 naam   --> M. van de IJsjes" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 geslacht:  --> M" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 telefoonnummer '' --> '1234'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 geboortedatum: 1900-01-01 --> 1972-01-01" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 para_classificatie: '' --> 'test'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 wa_id '' --> '1234'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 in NL heeft slechte postcode: ''" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 sinds_datum 1900-01-01 --> 2000-01-01" in self.stdout.getvalue())
        self.stdout = OutputBuffer()

        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(parser.moet_opslaan)
        self.assertTrue(parser.data_is_valid)

        self.assertEqual(sporter.wa_id, '1234')
        self.assertEqual(sporter.telefoon, '1234')
        self.assertEqual(sporter.geslacht, 'M')
        self.assertEqual(sporter.voornaam, 'M.')
        self.assertEqual(sporter.achternaam, 'van de IJsjes')

        # 2e variaties
        member = {
            'name': 'IJsjes (Erelid KHSN)',     # is_erelid
            'prefix': "D'i",                    # variatie
            'first_name': 'L@ve',               # rare tekens in naam
            'initials': None,
            'gender': 'F',                      # wordt V
            'phone_mobile': None,
            'phone_private': '1234',
            'phone_business': None,
            'birthplace': 'boogstad',           # wordt Boogstad
            'birthday': '1972-01-02',           # mutatie
            'para_code': 'test',
            'postal_code': '1234 AB',
            'address': 'Eerste regel\nTweede regel\n1234 AB  Plaatsnaam',
            'iso_abbr': 'NL',
            'location': '',
            'wa_id': '1234',
            'email': 'user1@test.not',
            'member_from': '2000-01-01',
        }

        SporterVoorkeuren.objects.create(sporter=sporter)

        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)

        parser.verwerk()

        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(parser.moet_opslaan)
        self.assertTrue(parser.data_is_valid)

        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 1 rare tekens in naam \"L@ve D'i IJsjes\"" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 naam M. van de IJsjes --> L@ve D'i IJsjes" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 is_erelid False --> True" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 voorkeuren: wedstrijd geslacht vastgezet" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 geboorteplaats 'IJspegel' --> 'Boogstad'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 geboortedatum: 1972-01-01 --> 1972-01-02" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 geboortedatum: 1972-01-01 --> 1972-01-02" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 geboortedatum: 1972-01-01 --> 1972-01-02" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 postadres_3 '' --> '1234 AB  Plaatsnaam'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 postadres_3 '' --> '1234 AB  Plaatsnaam'" in self.stdout.getvalue())
        self.stdout = OutputBuffer()

        self.assertTrue(sporter.is_erelid)
        self.assertEqual(sporter.geslacht, 'V')
        self.assertEqual(sporter.geboorteplaats, 'Boogstad')
        self.assertEqual(sporter.postadres_1, 'Eerste regel')
        self.assertEqual(sporter.postadres_2, 'Tweede regel')
        self.assertEqual(sporter.postadres_3, '1234 AB  Plaatsnaam')
        self.assertEqual(sporter.email, 'user1@test.not')

        # 3e variatie
        member = {
            'name': 'Schutter(s)',              # variatie
            'prefix': "van",                    # variatie
            'first_name': ':-)',                # onbalans in haakjes
            'initials': None,
            'gender': 'F',                      # gelijk houden
            'phone_mobile': None,
            'phone_private': '123456',          # mutatie
            'phone_business': None,
            'birthplace': "'s Gravenhage",      # variatie
            'birthday': '1972-01-03',           # mutatie
            'para_code': None,
            'postal_code': '1234 AB',
            'address': None,                    # variatie 'Eerste regel\nTweede regel\n1234 AB  Plaatsnaam',
            'iso_abbr': 'NL',
            'location': 'Boogstad',
            'wa_id': '12345',                   # mutatie
            'email': 'user@test.not',           # mutatie
            'member_from': '2000-01-01',
        }

        is_nieuw = True

        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)

        parser.verwerk()

        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(parser.moet_opslaan)
        self.assertTrue(parser.data_is_valid)

        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 1 onbalans in haakjes in ':-) van Schutter'" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 verwijder toevoeging achternaam: 'Schutter(s)' --> 'Schutter'" in self.stdout.getvalue())

        # nog een keer, dan zijn er geen mutatie
        parser.verwerk()
        self.stdout = OutputBuffer()

        # 4e variatie
        member = {
            'name': 'Schutter',
            'prefix': '',                       # variatie
            'first_name': '1e',
            'initials': None,
            'gender': 'X',                      # variatie
            'phone_mobile': None,
            'phone_private': None,
            'phone_business': None,
            'birthplace': None,
            'birthday': '1972-01-03',           # gelijk houden
            'para_code': None,
            'postal_code': '1234',
            'address': 'Eerste regel 1\nGeen postcode',     # error
            'iso_abbr': 'BE',
            'location': 'Boogstad',
            'wa_id': '12345',                   # mutatie
            'email': 'user@test.not',
            'member_from': '2000-01-01',
        }

        is_nieuw = False
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)

        parser.verwerk()

        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(parser.moet_opslaan)
        self.assertTrue(parser.data_is_valid)

        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 1 geslacht: V --> X" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 voorkeuren: wedstrijd geslacht instelbaar gemaakt" in self.stdout.getvalue())
        self.assertTrue("] Lid 1 : postcode '1234' niet gevonden in adres 'Eerste regel 1\\nGeen postcode'" in self.stdout.getvalue())
        self.stdout = OutputBuffer()

        # 5e variatie
        member = {
            'name': '',                         # variatie
            'prefix': '',
            'first_name': '1e',
            'initials': None,
            'gender': 'X',
            'phone_mobile': None,
            'phone_private': None,
            'phone_business': None,
            'birthplace': None,
            'birthday': '1972-01-03',
            'para_code': None,
            'postal_code': '1234',
            'address': 'Eerste regel 1\n1234 Boogstad',
            'iso_abbr': 'BE',
            'location': 'Boogstad',
            'wa_id': '12345',
            'email': 'user@test.not',
            'member_from': '2000-01-01',
        }

        is_nieuw = False
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)

        parser.verwerk()

        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(parser.moet_opslaan)
        self.assertFalse(parser.data_is_valid)

        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 1 heeft geen achternaam" in self.stdout.getvalue())

    def test_bepaal_soort_lid(self):
        lidmaatschap_jaar = timezone.now().year
        sporter = Sporter(lid_nr=100000)
        is_nieuw = True

        # GEBLOKKEERD_LID
        member = {
            'blocked': True,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.GEBLOKKEERD_LID)


        # overleden, lang geleden
        member = {
            'blocked': False,                   # verplicht
            'date_of_death': '1900-01-01',
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.LANG_AFGEMELD_LID)
        self.assertTrue(sporter.is_overleden)


        # overleden, recent
        member = {
            'blocked': False,                   # verplicht
            'date_of_death': '%s-01-01' % timezone.now().year,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.AFGEMELD_LID)
        self.assertTrue(sporter.is_overleden)


        # overleden, slechte datum
        sporter.is_overleden = False
        member = {
            'blocked': False,                   # verplicht
            'date_of_death': '1900-01-40',      # bad
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.AFGEMELD_LID)
        self.assertTrue(sporter.is_overleden)
        sporter.is_overleden = False

        # print(self.stdout.getvalue())
        # self.assertTrue("] Lid 100000 is overleden op 1900-01-01" in self.stdout.getvalue())
        self.assertTrue("] Lid 100000 heeft geen valide datum van overlijden: '1900-01-40'" in self.stdout.getvalue())
        self.stdout = OutputBuffer()


        # TOEKOMSTIG_LID
        member = {
            'blocked': False,               # verplicht
            'date_of_death': None,          # verplicht
            'member_club_until': None,      # nog geen lid bij een vereniging
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.TOEKOMSTIG_LID)
        # print(self.stdout.getvalue())


        # LANG_AFGEMELD_LID
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': '2000-01-01',      # in een ver ver verleden
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.LANG_AFGEMELD_LID)


        # TOT_EINDE_JAAR
        gisteren_str = (timezone.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        sporter.lid_tot_einde_jaar = lidmaatschap_jaar
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': gisteren_str,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.TOT_EINDE_JAAR)


        # AFGEMELD_LID
        gisteren_str = (timezone.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        sporter.lid_tot_einde_jaar = lidmaatschap_jaar - 1
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': gisteren_str,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.AFGEMELD_LID)

        # AFGEMELD_LID, slechte datum
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': '2020-01-40',      # bad
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.KAN_NIET_BEPALEN)
        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 100000 heeft foutieve member_club_until: '2020-01-40'" in self.stdout.getvalue())
        self.stdout = OutputBuffer()


        # ACTIEF_LID, afmelddatum in de toekomst
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': '2200-02-02',      # in de toekomst
            'member_club_from': '2000-01-01',
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        sporter.sinds_datum = datetime.date(year=2000, month=1, day=2)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.ACTIEF_LID)

        # nog een keer, aanpassing bij bestaande sporter
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar,
                    False,      # is_nieuw
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        sporter.sinds_datum = datetime.date(year=2000, month=1, day=2)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.ACTIEF_LID)

        # nog een keer, dan is er geen verschil
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.ACTIEF_LID)

        self.stdout = OutputBuffer()

        # geen aanmelddatum
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': '9999-12-31',      # geen einddatum bekend
            'member_club_from': None,               # bad
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.KAN_NIET_BEPALEN)

        # ACTIEF_LID, slechte aanmelddatum
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': '9999-12-31',      # geen einddatum bekend
            'member_club_from': '2000-01-40',       # bad
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.KAN_NIET_BEPALEN)

        # TOEKOMSTIG_LID
        member = {
            'blocked': False,                       # verplicht
            'date_of_death': None,                  # verplicht
            'member_club_until': '9999-12-31',      # geen einddatum bekend
            'member_club_from': '%s-01-01' % (lidmaatschap_jaar + 1),     # in de toekomst
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.bepaal_soort_lid()
        self.assertEqual(parser.soort_lid, SoortLid.TOEKOMSTIG_LID)

        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 100000 is actief maar heeft geen member_club_from" in self.stdout.getvalue())
        self.assertTrue("] Lid 100000 heeft geen valide member_club_from: '2000-01-40'" in self.stdout.getvalue())
        self.assertTrue("] Lid 100000 lidmaatschap gaat pas in op datum:" in self.stdout.getvalue())

    def test_verwerk_vereniging(self):
        lidmaatschap_jaar = timezone.now().year
        sporter = Sporter(lid_nr=100000)
        is_nieuw = True

        # geen vereniging
        sporter.bij_vereniging = None
        member = {
            'club_number': None,        # verplicht veld
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.verwerk_vereniging()

        # lid tot einde jaar
        sporter.bij_vereniging = self.ver
        sporter.lid_tot_einde_jaar = lidmaatschap_jaar
        sporter.is_actief_lid = True
        member = {
            'club_number': None,        # verplicht veld
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.verwerk_vereniging()
        # print(self.stdout.getvalue())
        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(sporter.is_actief_lid)

        # aanmelden
        sporter.bij_vereniging = None
        sporter.lid_tot_einde_jaar = 0
        sporter.is_actief_lid = False
        member = {
            'club_number': 1001,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.verwerk_vereniging()
        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 100000 aangemeld bij vereniging [1001] Tweede Club" in self.stdout.getvalue())
        self.stdout = OutputBuffer()
        self.assertTrue(parser.moet_opslaan)
        self.assertFalse(parser.moet_blokkeren)
        self.assertTrue(sporter.is_actief_lid)

        # einde lidmaatschap
        sporter.bij_vereniging = self.ver
        sporter.lid_tot_einde_jaar = lidmaatschap_jaar - 1      # let op!
        sporter.is_actief_lid = True
        member = {
            'club_number': None,        # verplicht veld
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.verwerk_vereniging()
        #print(self.stdout.getvalue())
        self.assertTrue(parser.moet_blokkeren)

        # overstap
        sporter.bij_vereniging = self.ver
        sporter.lid_tot_einde_jaar = lidmaatschap_jaar
        sporter.is_actief_lid = True
        member = {
            'club_number': 1001,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.verwerk_vereniging()
        # print(self.stdout.getvalue())
        self.assertTrue("] Lid 100000 overstap van vereniging [1000] Grote Club naar [1001] Tweede Club" in self.stdout.getvalue())
        self.assertTrue("" in self.stdout.getvalue())
        self.assertTrue(parser.moet_opslaan)
        self.assertFalse(parser.moet_blokkeren)

        # slecht ver_nr
        member = {
            'club_number': 9999,
        }
        parser = MemberParser(
                    member, sporter, lidmaatschap_jaar, is_nieuw,
                    self.ref_ver, self._out_func, self._out_func, self._out_func)
        parser.verwerk_vereniging()
        self.assertTrue("] Lid 100000 kan vereniging 9999 niet vinden" in self.stdout.getvalue())
        self.assertFalse(parser.data_is_valid)

        # coverage
        ver_str = get_vereniging_str(None)
        self.assertEqual(ver_str, "'geen'")

        ver_str = get_vereniging_str(self.ver)
        self.assertEqual(ver_str, '[1000] Grote Club')


# end of file
