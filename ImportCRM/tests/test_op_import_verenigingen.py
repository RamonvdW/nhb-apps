# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase, override_settings
from Geo.models import Regio
from ImportCRM.operations import ImportCrmVerenigingen, ImportCrmGeo, ImportCrmFuncties
from Sporter.models import Sporter
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Vereniging.models import Vereniging
from Wedstrijden.models import WedstrijdKorting


class TestImportCRMOpImportVerenigingen(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_verenigingen """

    def setUp(self):
        """ initialisatie van de test case """

        # maak een test vereniging
        self.ver = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))

        stdout = OutputBuffer()
        self.ref_geo = ImportCrmGeo(stdout, dryrun=True)
        self.ref_functies = ImportCrmFuncties(stdout, dryrun=True)

    def test_import_verenigingen(self):
        # niet alle keys die nodig zijn
        data_clubs = [
            {
                "club_number": 1000,
            }
        ]

        stdout = OutputBuffer()
        l = ImportCrmVerenigingen(stdout, dryrun=False)
        l.zet_refs(self.ref_geo, self.ref_functies)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertEqual(stdout.getvalue().count("[ERROR] [FATAL] Verplichte sleutel"), 12)

        data_clubs = [
            {
                "club_number": 1000,
                "region_number": 101,
                "name": "Grote club",
                "prefix": "De",
                "email": "groteclub@test.not",
                "website": "https://www.test.not",
                "address": "Vizier 5\n1111 AA  Boogstad",
                "location_name": "Boogstad",
                "phone_business": None,
                "coc_number": "12345678",
                "iban": "NL30ABNA3643842074",     # willekeurige maar valide IBAN
                "bic": settings.BEKENDE_BIC_CODES[0],
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmVerenigingen(stdout, dryrun=False)
        l.zet_refs(self.ref_geo, self.ref_functies)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertEqual(stdout.getvalue().count('[INFO] Wijziging van '), 11)  # regio, naam, plaats, kvk, email, vanaf, adres 1+2, iban, bic, www
        self.assertTrue('[INFO] Vereniging [1368] Tijdelijk is verwijderd' in stdout.getvalue())

        data_clubs = [
            {
                # slecht verenigingsnummer
                "club_number": 'x',
                "region_number": None,
                "name": None,
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": None,
                "bic": None,
                "member_from": None,
                "member_until": None,
            },
            # afgemelde vereniging
            {
                "club_number": 1000,
                "member_until": "2020-02-02",       # afgemeld
            },
            # slechte velden
            {
                "club_number": 1000,
                "region_number": 101,
                "name": "Test (geen deelname wedstrijden)",     # suffix wordt verwijderd
                "prefix": None,                     # variant: leeg
                "email": None,                      # geeft warning
                "website": None,                    # variant: leeg
                "address": "Hallo",
                "location_name": None,              # variant: leeg
                "phone_business": "+3165432100",
                "coc_number": "1234",               # geeft warning
                "iban": "NL91RABO012345",           # moet 18 lang zijn, wordt leeg gemaakt
                "bic": "BLABLA",                    # moet 8 lang zijn, wordt leeg gemaakt
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # slechte velden
            {
                "club_number": 1001,
                "region_number": 101,
                "name": "Nieuwe club",
                "prefix": None,
                "email": "nieuweclub@test.not",
                "website": "geen valide url",
                "address": "",
                "location_name": None,
                "phone_business": None,             # variant: leeg
                "coc_number": None,                 # variant: leeg
                "iban": None,
                "bic": "BLA00BLA",                  # BIC zonder IBAN
                "member_from": "bad",
                "member_until": "9999-12-31",
            },
            {
                "club_number": 1002,
                "region_number": 101,
                "name": "Laatste club",
                "prefix": None,
                "email": "laatsteclub@test.not",
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": "NL91RABO0123456789",       # IBAN zonder BIC
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # vereniging met geen_wedstrijden=True
            {
                "club_number": settings.CRM_IMPORT_GEEN_WEDSTRIJDEN[0],
                "region_number": 101,
                "name": "Mooiste club",
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": None,                       # geen IBAN of BIC
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # vereniging die nooit verwijderd zal worden
            {
                "club_number": settings.CRM_IMPORT_BEHOUD_CLUB[0],
                "region_number": 101,
                "name": "Behouden club",
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": None,
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # club met onbekende regio kan niet aangemaakt worden
            {
                "club_number": 1004,
                "region_number": 999,           # fout: onbekende regio
                "name": "Nette club",
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": "NL99ABNA364384207a",   # foutieve IBAN van juiste lengte
                "bic": "BLA00BLA",              # onbekende BIC
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # vereniging die later verwijderd zal worden
            {
                "club_number": 1005,
                "region_number": 102,
                "name": "Nette club",
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": None,
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmVerenigingen(stdout, dryrun=False)
        l.zet_refs(self.ref_geo, self.ref_functies)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] Geen valide verenigingsnummer: 'x' (geen getal)" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1000 (Test) heeft geen contact email" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1000 KvK nummer '1234' moet 8 cijfers bevatten" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1001 heeft geen KvK nummer" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1001 website url: 'geen valide url' bevat fout" in stdout.getvalue())
        self.assertTrue("[ERROR] Vereniging 1000 adres bestaat niet uit 2 regels: 'Hallo'" in stdout.getvalue())
        self.assertTrue("[ERROR] Vereniging 1000 heeft BIC 'BLABLA' met foute lengte 6 (niet 8)" in stdout.getvalue())
        self.assertTrue("[ERROR] Vereniging 1000 heeft IBAN 'NL91RABO012345' met foute lengte 14 (niet 18)" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1001 heeft een BIC zonder IBAN: 'BLA00BLA', None" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1002 heeft een IBAN zonder BIC: None, 'NL91RABO0123456789'" in stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging 1004 heeft een onbekende BIC code 'BLA00BLA'" in stdout.getvalue())
        self.assertTrue("[ERROR] Vereniging 1004 heeft een foutieve IBAN: 'NL99ABNA364384207a'" in stdout.getvalue())
        self.assertTrue("[ERROR] Vereniging 1004 hoort bij onbekende regio 999" in stdout.getvalue())

        # foutafhandeling
        ver = l.vind_vereniging('fout')
        self.assertIsNone(ver)

        # ondersteuning voor crash test cli
        with self.assertRaises(Exception):
            data_clubs = [
                {
                    "club_number": "crash",     # speciaal
                    "region_number": None,
                    "name": None,
                    "prefix": None,
                    "email": None,
                    "website": None,
                    "address": None,
                    "location_name": None,
                    "phone_business": None,
                    "coc_number": None,
                    "iban": None,
                    "bic": None,
                    "member_from": None,
                    "member_until": None,
                }
            ]
            stdout = OutputBuffer()
            l = ImportCrmVerenigingen(stdout, dryrun=True)     # dryrun is verplicht
            l.zet_refs(self.ref_geo, self.ref_functies)
            l.importeer(data_clubs)

        # mutaties en verwijderen van verenigingen
        data_clubs = [
            {
                "club_number": 1000,
                "region_number": 101,
                "name": "Test",
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": "+3165432100",
                "coc_number": None,
                "iban": None,
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # deze wordt gewijzigd naar 'geen wedstrijden'
            {
                "club_number": 1001,
                "region_number": 101,
                "name": "Nieuwe club",
                "prefix": None,
                "email": "nieuweclub@test.not",
                "website": None,
                "address": "",
                "location_name": None,
                "phone_business": None,             # variant: leeg
                "coc_number": None,                 # variant: leeg
                "iban": None,
                "bic": None,
                "member_from": "bad",
                "member_until": "9999-12-31",
            },
            # behoud deze vereniging
            {
                "club_number": settings.CRM_IMPORT_GEEN_WEDSTRIJDEN[0],
                "region_number": 999,               # geeft fout
                "name": "Mooiste club",
                "prefix": None,
                "email": None,
                "website": None,
                "address": None,
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": None,
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # nieuwe vereniging, met dryrun
            {
                "club_number": 1009,
                "region_number": 101,
                "name": "Nieuwe club",
                "prefix": None,
                "email": "nieuweclub@test.not",
                "website": None,
                "address": "",
                "location_name": None,
                "phone_business": None,
                "coc_number": None,
                "iban": None,
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            },
            # 1002 en 1005 worden verwijderd
        ]

        # koppel een lid aan vereniging 1002
        # zodat deze niet verwijderd kan worden
        Sporter.objects.create(
                lid_nr=1,
                voornaam='',
                achternaam='',
                email='',
                geboorte_datum='2000-01-01',
                geslacht='M',
                para_classificatie='',
                sinds_datum='2000-01-01',
                bij_vereniging=l.vind_vereniging(1002),
                lid_tot_einde_jaar=1)

        with override_settings(CRM_IMPORT_GEEN_WEDSTRIJDEN=list(settings.CRM_IMPORT_GEEN_WEDSTRIJDEN) + [1001]):
            stdout = OutputBuffer()
            l = ImportCrmVerenigingen(stdout, dryrun=True)
            l.zet_refs(self.ref_geo, self.ref_functies)
            l.importeer(data_clubs)
            # print(stdout.getvalue())
            self.assertTrue("[INFO] Wijziging van 'geen wedstrijden' van vereniging 1001: False --> True" in stdout.getvalue())
            self.assertTrue("[INFO] Wijziging van 'aangesloten_vanaf' vereniging 1001:  --> 1990-01-01" in stdout.getvalue())
            self.assertTrue("[ERROR] Kan vereniging 1377 niet wijzigen naar onbekende regio 999" in stdout.getvalue())
            self.assertTrue("[ERROR] Kan vereniging [1002] Laatste club met 1 leden niet verwijderen" in stdout.getvalue())

        # zorg dat vereniging 1005 niet verwijderd kan worden
        WedstrijdKorting.objects.create(
                geldig_tot_en_met='2000-01-01',
                uitgegeven_door=l.vind_vereniging(1005),
                voor_sporter=None)

        # verwijderen (geen dryrun)
        stdout = OutputBuffer()
        l = ImportCrmVerenigingen(stdout, dryrun=False)
        l.zet_refs(self.ref_geo, self.ref_functies)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[WARNING] Vereniging [1005] Nette club is nog in gebruik en kan daarom niet verwijderen" in stdout.getvalue())

# end of file
