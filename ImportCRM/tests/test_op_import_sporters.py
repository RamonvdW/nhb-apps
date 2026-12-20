# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from Evenement.models import EvenementInschrijving, Evenement
from Geo.models import Regio
from Locatie.models import EvenementLocatie
from ImportCRM.operations import ImportCrmSporters, ImportCrmVerenigingen
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Records.models import IndivRecord
from Sporter.models import Sporter
from Vereniging.models import Vereniging
from datetime import datetime


class TestImportCRMOpImportSporters(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_sporters """

    def setUp(self):
        """ initialisatie van de test case """

        # maak een test vereniging
        ver1 = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))
        self.ver = ver1

        self.ver_gast = Vereniging.objects.get(ver_nr=settings.EXTERN_VER_NR)

        stdout = OutputBuffer()
        self.ref_ver = ImportCrmVerenigingen(stdout, dryrun=True)

    def test_import_verenigingen(self):

        # niet alle verplichte keys die nodig zijn
        data_members = [
            {
                "member_number": 100001,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=True)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertEqual(stdout.getvalue().count('[ERROR] [FATAL] Verplichte sleutel'), 25)

        now = timezone.now()
        next_year = now.year + 1

        data_members = [
            {   # eerste record moet alle keys hebben
                # lang geleden afgemeld lid
                "member_number": 100001,
                "blocked": False,
                "club_number": 1000,
                "member_club_from": "2022-01-01",
                "member_club_until": "2022-12-31",
                "name": "Tester van der Test",
                "prefix": None,
                "first_name": "Tester",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100001@test.not",
                "gender": "F",
                "para_code": None,
                "address": "verplicht",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "date_of_death": None,
                "member_from": "2000-01-01",
            },
            {
                # toekomstig lid
                "member_number": 100002,
                "blocked": False,
                "club_number": None,                # nu geen club
                "member_club_from": None,           # nog geen datum
                "member_club_until": None,
                "date_of_death": None,
            },
            {
                # recent afgemeld; nu niet lid bij een vereniging
                "member_number": 100003,
                "blocked": False,
                "date_of_death": None,
                "member_club_from": "2000-01-01",
                "member_club_until": "%s-12-31" % (now.year - 1),
                #"club_number": 1234,
            },
            {
                # slechte datum einde lidmaatschap
                "member_number": 100004,
                "blocked": False,
                "date_of_death": None,
                "member_club_until": "2022-12-32",      # bad
                "member_club_from": "2022-01-01",
            },
            {
                # toekomstig lid
                "member_number": 100005,
                "blocked": False,
                "date_of_death": None,
                "member_club_until": "9999-12-31",
                "member_club_from": "%s-01-01" % next_year,     # toekomstig
            },
            {
                # blocked
                "member_number": 100006,
                "blocked": True,
            },
            {
                # overleden
                "member_number": 100007,
                "blocked": False,
                "date_of_death": "2022-08-07",
            },
            {
                # slechte datum van overlijden
                "member_number": 100008,
                "blocked": False,
                "date_of_death": "2022-08-40",      # bad
            },
            {
                # geen valide lidnummer
                "member_number": "xx",
            },
            {
                # skip member
                "member_number": settings.CRM_IMPORT_SKIP_MEMBERS[0],
            },
            {
                # in de toekomst geen lid meer, dus nu nog actief lid
                "member_number": 100009,
                "blocked": False,
                "date_of_death": None,
                "member_club_until": "%s-01-01" % next_year,  # toekomstig
                "member_club_from": "2000-01-01",
                "club_number": 1000,
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100009@test.not",
                "gender": "F",
                "para_code": "para",
                "address": "Postcode verplicht\n1234 Boogstad",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "1234",
                "member_from": "2000-01-01",
            },
            {
                # actief lid zonder vanaf datum
                "member_number": 100010,
                "blocked": False,
                "date_of_death": None,
                "member_club_until": "9999-12-31",
                "member_club_from": None,       # warning
            },
            {
                # actief lid met slechte vanaf datum
                "member_number": 100011,
                "blocked": False,
                "date_of_death": None,
                "member_club_until": "9999-12-31",
                "member_club_from": "2000-00-00",       # bad
            },
            {
                # normaal lid
                "member_number": 100012,
                "blocked": False,
                "date_of_death": None,
                "member_club_until": "9999-12-31",
                "member_club_from": "2000-01-01",
                "club_number": settings.CRM_IMPORT_BEHOUD_CLUB[0],
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100012@test.not",
                "gender": "M",
                "para_code": "",
                "address": "Draaipees 1\n1234 AB  Boogstad",
                "postal_code": "1234 AB",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "NL",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "member_from": "2000-01-01",
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=True, verbose=True)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] Foutief member_number: 'xx' (geen getal)" in stdout.getvalue())
        self.assertTrue("[ERROR] Lid 100004 heeft foutieve member_club_until: '2022-12-32'" in stdout.getvalue())
        self.assertTrue("[INFO] Lid 100005 lidmaatschap gaat pas in op datum: " in stdout.getvalue())
        self.assertTrue("[WARNING] Lid 100010 is actief maar heeft geen member_club_from" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100001, soort_lid=SoortLid.LANG_AFGEMELD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100002, soort_lid=SoortLid.TOEKOMSTIG_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100003, soort_lid=SoortLid.AFGEMELD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100004, soort_lid=SoortLid.KAN_NIET_BEPALEN" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100005, soort_lid=SoortLid.TOEKOMSTIG_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100006, soort_lid=SoortLid.GEBLOKKEERD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100007, soort_lid=SoortLid.LANG_AFGEMELD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100008, soort_lid=SoortLid.AFGEMELD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100009, soort_lid=SoortLid.ACTIEF_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100010, soort_lid=SoortLid.KAN_NIET_BEPALEN" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100011, soort_lid=SoortLid.KAN_NIET_BEPALEN" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100012, soort_lid=SoortLid.ACTIEF_LID" in stdout.getvalue())
        self.assertTrue("[ERROR] Lid 100012 kan vereniging 1999 niet vinden" in stdout.getvalue())

        # nog een keer, geen dry-run
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)

        self.assertEqual(Sporter.objects.count(), 0)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertEqual(Sporter.objects.count(), 1)

        sporter = Sporter.objects.get(lid_nr=100009)
        self.assertTrue(sporter.is_actief_lid)
        self.assertIsNotNone(sporter.bij_vereniging)
        self.assertEqual(sporter.bij_vereniging.ver_nr, 1000)
        self.assertEqual(sporter.lid_tot_einde_jaar, now.year)

        # paar kleine variaties
        data_members = [
            {
                "member_number": 100009,
                "blocked": False,
                "club_number": 1000,
                "member_club_from": "2020-01-01",
                "member_club_until": "9999-12-31",              # mutatie
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "",                                    # no email
                "gender": "F",
                "para_code": "para",
                "address": "Postcode verplicht\n1234 Boogstad",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "date_of_death": None,
                "member_from": "2020-01-01",
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False, verbose=True)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertFalse('[ERROR]' in stdout.getvalue())
        self.assertTrue("[INFO] Lid 100009 sinds_datum 2000-01-01 --> 2020-01-01" in stdout.getvalue())
        self.assertTrue("[WARNING] Lid 100009 heeft geen valide e-mail ()" in stdout.getvalue())

        sporter = Sporter.objects.get(lid_nr=100009)
        self.assertTrue(sporter.is_actief_lid)     # geblokkeerd
        self.assertIsNotNone(sporter.bij_vereniging)
        self.assertEqual(sporter.bij_vereniging.ver_nr, 1000)
        self.assertEqual(sporter.lid_tot_einde_jaar, now.year)

    def test_blokkeer_geen_ver(self):
        now = timezone.now()

        # maak lid 100009 aan
        Sporter.objects.create(
                lid_nr=100009,
                voornaam='',
                achternaam='',
                email="user100009@test.not",
                geboorte_datum='1972-01-01',
                geslacht='V',
                para_classificatie='',
                sinds_datum='2020-01-01',
                is_actief_lid=True,
                bij_vereniging=self.ver,
                lid_tot_einde_jaar=now.year,
                account=None)

        # case: wordt geblokkeerd door fout tijdens parsen (trigger: geen vereniging)
        data_members = [
            # eerste record moet alle velden hebben
            {
                # wordt geblokkeerd
                "member_number": 100009,
                "blocked": False,
                "club_number": None,                # zorgt voor blokkering
                "member_club_from": "2020-01-01",
                "member_club_until": "9999-12-31",
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100009@test.not",
                "gender": "F",
                "para_code": "para",
                "address": "Postcode verplicht\n1234 Boogstad",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "date_of_death": None,
                "member_from": "2020-01-01",
            },
        ]

        # ook meenemen: situatie week 1 + 2 van het nieuwe jaar
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, import_date=datetime(year=now.year+1, month=1, day=7), dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())

        # controleer dat de sporter actief gehouden is ivm lid_tot_einde_jaar
        sporter = Sporter.objects.get(lid_nr=100009)
        self.assertTrue(sporter.is_actief_lid)     # geblokkeerd
        self.assertIsNotNone(sporter.bij_vereniging)
        self.assertEqual(sporter.bij_vereniging.ver_nr, 1000)
        self.assertEqual(sporter.lid_tot_einde_jaar, now.year)

        # zet het lid_tot_einde_jaar een jaartje terug
        # zodat de sporter wel inactief gemaakt wordt
        sporter.lid_tot_einde_jaar -= 1
        sporter.save()

        # forceer situatie na 15 januari (ivm test runs tussen 1 en 15 jan)
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, import_date=datetime(year=now.year, month=1, day=16), dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())

        self.assertTrue("[INFO] Lid 100009: is_actief_lid ja --> nee (want blocked)" in stdout.getvalue())
        self.assertTrue("[INFO] Lid 100009: bij_vereniging 1000 --> geen" in stdout.getvalue())

        sporter = Sporter.objects.get(lid_nr=100009)
        self.assertFalse(sporter.is_actief_lid)     # geblokkeerd
        self.assertIsNone(sporter.bij_vereniging)

        # deblokkeren
        data_members = [
            {
                # weer actief lid
                "member_number": 100009,
                "blocked": False,
                "club_number": 1000,                    # mutatie
                "member_club_from": "2020-01-01",
                "member_club_until": "9999-12-31",
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100009@test.not",
                "gender": "F",
                "para_code": "para",
                "address": "Postcode verplicht\n1234 Boogstad",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "date_of_death": None,
                "member_from": "2020-01-01",
            },
        ]

        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())

        self.assertTrue("[INFO] Lid 100009 aangemeld bij vereniging [1000] Grote Club" in stdout.getvalue())

        sporter = Sporter.objects.get(lid_nr=100009)
        self.assertTrue(sporter.is_actief_lid)
        self.assertIsNotNone(sporter.bij_vereniging)
        self.assertEqual(sporter.bij_vereniging.ver_nr, 1000)

    def test_blocked_vlag(self):
        now = timezone.now()

        self.assertTrue(settings.EXTERN_VER_NR in settings.CRM_IMPORT_BEHOUD_CLUB)

        # maak lid 100009 aan
        Sporter.objects.create(
                lid_nr=100009,
                voornaam='',
                achternaam='',
                email="user100009@test.not",
                geboorte_datum='1972-01-01',
                geslacht='V',
                para_classificatie='',
                sinds_datum='2020-01-01',
                is_actief_lid=True,
                bij_vereniging=self.ver,
                lid_tot_einde_jaar=now.year,
                account=None)

        # case: wordt geblokkeerd omdat de blokkeer vlag gezet is in het CRM
        data_members = [
            {
                # wordt geblokkeerd
                "member_number": 100009,
                "blocked": True,              # zorgt voor blokkering
                "club_number": 1000,
                "member_club_from": "2020-01-01",
                "member_club_until": "9999-12-31",
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100009@test.not",
                "gender": "F",
                "para_code": "para",
                "address": "Postcode verplicht\n1234 Boogstad",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "date_of_death": None,
                "member_from": "2020-01-01",
            },
        ]

        # situatie week 1 + 2 van het nieuwe jaar
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, import_date=datetime(year=now.year, month=1, day=7), dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())

        self.assertTrue("[INFO] Lid 100009: is_actief_lid ja --> nee (want blocked)" in stdout.getvalue())
        self.assertTrue("[INFO] Lid 100009: bij_vereniging 1000 --> geen" in stdout.getvalue())

        sporter = Sporter.objects.get(lid_nr=100009)
        self.assertFalse(sporter.is_actief_lid)     # geblokkeerd
        self.assertIsNone(sporter.bij_vereniging)

        return

    def test_verwijderd(self):
        # lid 100009 wordt verwijderd

        now = timezone.now()

        account = self.e2e_create_account('100009', "user100009@test.not", '')

        # maak lid 100009 aan
        sporter = Sporter.objects.create(
                lid_nr=100009,
                voornaam='',
                achternaam='',
                email="user100009@test.not",
                geboorte_datum='1972-01-01',
                geslacht='V',
                para_classificatie='',
                sinds_datum='2020-01-01',
                is_actief_lid=False,
                bij_vereniging=None,
                lid_tot_einde_jaar=now.year - 1,
                account=account)

        # maak een gast-acacount aan
        # die staan niet in het CRM en worden altijd behouden
        Sporter.objects.create(
                lid_nr=800001,
                voornaam='',
                achternaam='',
                email="gast800001@test.not",
                geboorte_datum='2010-01-01',
                geslacht='M',
                para_classificatie='',
                sinds_datum='2026-01-01',
                is_actief_lid=True,
                bij_vereniging=self.ver_gast,           # relevant
                lid_tot_einde_jaar=now.year,
                # is_gast=True,     # niet relevant
                account=None)

        # koppel zowel de sporter als account aan een evenement inschrijving, zodat deze niet verwijderd kan worden
        locatie = EvenementLocatie.objects.create(
                        vereniging=self.ver,
                        adres='',
                        notities='')

        evenement = Evenement.objects.create(
                        organiserende_vereniging=self.ver,
                        datum='2000-01-01',
                        locatie=locatie)

        inschrijving = EvenementInschrijving.objects.create(
                            wanneer=timezone.now(),
                            evenement=evenement,
                            sporter=sporter,
                            bestelling_regel=None,
                            koper=account)

        # maak een recordhouder aan (die worden niet verwijderd)
        record_sporter = Sporter.objects.create(
                                lid_nr=100042,
                                voornaam='Record',
                                achternaam='Houder',
                                unaccented_naam='Record Houder',
                                email='recordhouder@test.net',
                                geboorte_datum='2001-02-03',
                                geslacht='F',
                                para_classificatie='',
                                sinds_datum='2012-11-10',
                                is_actief_lid=False,
                                bij_vereniging=None,
                                lid_tot_einde_jaar=2015,
                                account=None)

        IndivRecord.objects.create(
                volg_nr=1,
                discipline='18',            # Indoor
                soort_record='NL',
                geslacht='V',               # Vrouw
                leeftijdscategorie='S',     # Senior
                materiaalklasse='R',        # Recurve
                para_klasse='',
                sporter=record_sporter,
                naam='Record Houder',
                datum='2014-07-07',
                plaats='Boogstad',
                land='Boogland',
                score=1)

        data_members = [
            # 100009 is weg
            # 100042 blijft behouden (recordhouder)
            # 800001 blijft behouden (club in settings.CRM_IMPORT_BEHOUD_CLUB)
            {
                # wordt geblokkeerd
                "member_number": 100010,
                "blocked": True,                # zorgt voor blokkering
                "club_number": 1000,
                "member_club_from": "2020-01-01",
                "member_club_until": "9999-12-31",
                "name": "Test",
                "prefix": "van de",
                "first_name": "Testers",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100009@test.not",
                "gender": "F",
                "para_code": "para",
                "address": "Postcode verplicht\n1234 Boogstad",
                "postal_code": "1234",
                "location_name": "Boogstad",
                "phone_business": None,
                "phone_mobile": None,
                "phone_private": None,
                "iso_abbr": "BE",
                "latitude": "1",
                "longitude": "2",
                "wa_id": "",
                "date_of_death": None,
                "member_from": "2020-01-01",
            },
        ]

        self.assertEqual(Sporter.objects.count(), 3)

        # dryrun, voor extra coverage
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=True)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)

        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Lid 100009   [V, 1972] wordt nu verwijderd" in stdout.getvalue())
        self.assertTrue("[ERROR] Onverwachte fout bij het verwijderen van het Account:" in stdout.getvalue())
        self.assertTrue("[ERROR] Onverwachte fout bij het verwijderen van de Sporter:" in stdout.getvalue())

        # verwijder de evenementinschrijving, dan kan het verwijderen wel
        inschrijving.delete()

        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())

        self.assertTrue("[INFO] Lid 100009   [V, 1972] wordt nu verwijderd" in stdout.getvalue())
        self.assertEqual(Sporter.objects.count(), 2)

        # maak lid 100009 weer aan, dit keer zonder account
        Sporter.objects.create(
                lid_nr=100009,
                voornaam='',
                achternaam='',
                email="user100009@test.not",
                geboorte_datum='1972-01-01',
                geslacht='V',
                para_classificatie='',
                sinds_datum='2020-01-01',
                is_actief_lid=True,     # triggert corner case
                bij_vereniging=None,
                lid_tot_einde_jaar=now.year - 2,
                account=None)

        # corner case: zet lid op inactief
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=True)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)

        # repeat zonder dryrun
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Lid 100009: is_actief_lid: ja --> nee" in stdout.getvalue())
        # self.assertTrue("[INFO]             vereniging 'geen' --> geen" in stdout.getvalue())

        # nu echt verwijderen
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Lid 100009   [V, 1972] wordt nu verwijderd" in stdout.getvalue())
        self.assertEqual(Sporter.objects.count(), 2)


# end of file
