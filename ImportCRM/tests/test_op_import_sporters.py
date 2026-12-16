# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from Geo.models import Regio
from ImportCRM.operations import ImportCrmSporters, ImportCrmVerenigingen
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Vereniging.models import Vereniging
from datetime import timedelta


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
        self.assertEqual(stdout.getvalue().count('[ERROR] [FATAL] Verplichte sleutel'), 24)

        now = timezone.now()
        next_year = now.year + 1
        datum_vorige_maand_str = (now - timedelta(days=31)).strftime("%Y-%m-%d")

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
                "club_number": 1234,
                "member_club_from": "2000-01-01",
                "member_club_until": "%s-12-31" % (now.year - 1),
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
            },
            {
                # slechte datum einde lidmaatschap
                "member_number": 100004,
                "blocked": False,
                "club_number": None,
                "member_club_from": "2022-01-01",
                "member_club_until": "2022-12-32",      # bad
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
            },
            {
                # toekomstig lid
                "member_number": 100005,
                "blocked": False,
                "club_number": 1234,
                "member_club_from": "%s-01-01" % next_year,     # toekomstig
                "member_club_until": "9999-12-31",
                "name": "Tester van der Test",
                "prefix": None,
                "first_name": "Tester",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100001@test.not",
                "gender": "F",
                "para_code": None,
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
                #"club_number": None,
                #"member_club_from": "2022-01-01",
                #"member_club_until": "2022-08-08",
                "date_of_death": "2022-08-07",
            },
            {
                # slechte datum van overlijden
                "member_number": 100008,
                "blocked": False,
                #"club_number": None,
                #"member_club_from": "2022-01-01",
                #"member_club_until": "2022-08-08",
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
                # in de toekomst geen lid meer
                "member_number": 100009,
                "blocked": False,
                "club_number": 1000,
                "member_club_from": "2000-01-01",
                "member_club_until": "%s-01-01" % next_year,  # toekomstig
                "name": "Tester van der Test",
                "prefix": None,
                "first_name": "Tester",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100001@test.not",
                "gender": "F",
                "para_code": None,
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
            },
            {
                # actief lid zonder vanaf datum
                "member_number": 100010,
                "blocked": False,
                "club_number": 1000,
                "member_club_from": None,       # warning
                "member_club_until": "9999-12-31",
                "name": "Tester van der Test",
                "prefix": None,
                "first_name": "Tester",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100010@test.not",
                "gender": "F",
                "para_code": None,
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
            },
            {
                # actief lid met slechte vanaf datum
                "member_number": 100011,
                "blocked": False,
                "club_number": 1000,
                "member_club_from": "2000-00-00",       # bad
                "member_club_until": "9999-12-31",
                "name": "Tester van der Test",
                "prefix": None,
                "first_name": "Tester",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100001@test.not",
                "gender": "F",
                "para_code": None,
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
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=True, verbose=True)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] Foutief member_number: 'xx' (geen getal)" in stdout.getvalue())
        self.assertTrue("[ERROR] Lid 100004 heeft foutieve member_club_until: '2022-12-32'" in stdout.getvalue())
        self.assertTrue("[INFO] Lidmaatschap voor 100005 gaat pas in op datum: " in stdout.getvalue())
        self.assertTrue("[INFO] Lid 100007 is overleden op 2022-08-07" in stdout.getvalue())
        self.assertTrue("[WARNING] Lid 100008 heeft geen valide datum van overlijden: '2022-08-40'" in stdout.getvalue())
        self.assertTrue("[WARNING] Lid 100010 is actief maar heeft geen member_club_from" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100001, soort_lid=SoortLid.LANG_AFGEMELD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100002, soort_lid=SoortLid.TOEKOMSTIG_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100003, soort_lid=SoortLid.AFGEMELD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100004, soort_lid=SoortLid.KAN_NIET_BEPALEN" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100005, soort_lid=SoortLid.TOEKOMSTIG_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100006, soort_lid=SoortLid.GEBLOKKEERD_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100007, soort_lid=SoortLid.OVERLEDEN_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100008, soort_lid=SoortLid.OVERLEDEN_LID" in stdout.getvalue())
        self.assertTrue("[DEBUG] lid_nr=100011, soort_lid=SoortLid.KAN_NIET_BEPALEN" in stdout.getvalue())

        # nog een keer, geen dry-run
        stdout = OutputBuffer()
        l = ImportCrmSporters(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_members)

        # mutaties
        data_members = [
            {
                # net afgemeld; lid tot einde van het jaar (werkt pas als sporter opgeslagen is)
                "member_number": 100010,
                "blocked": False,
                "club_number": 1234,
                "member_club_from": "2020-01-01",
                "member_club_until": datum_vorige_maand_str,
                "name": "Tester van der Test",
                "prefix": None,
                "first_name": "Tester",
                "initials": "U.T.",
                "birthday": "1972-01-01",
                "birthplace": None,
                "email": "user100001@test.not",
                "gender": "F",
                "para_code": None,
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
            },
        ]


# end of file
