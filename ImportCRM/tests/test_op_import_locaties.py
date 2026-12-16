# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from Geo.models import Regio
from ImportCRM.operations import ImportCrmLocaties, ImportCrmVerenigingen
from Locatie.definities import BAAN_TYPE_BUITEN
from Locatie.models import WedstrijdLocatie
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Vereniging.models import Vereniging


class TestImportCRMOpImportLocaties(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_locaties """

    def setUp(self):
        """ initialisatie van de test case """

        # maak een test vereniging
        self.ver = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))

        # maak een buitenbaan aan (nog niet gekoppeld aan de vereniging)
        self.loc = WedstrijdLocatie.objects.create(
                        naam='',
                        baan_type=BAAN_TYPE_BUITEN,
                        adres='',
                        plaats='Stad')       # wordt aangepast naar Boogstad

        stdout = OutputBuffer()
        self.ref_ver = ImportCrmVerenigingen(stdout, dryrun=True)

    def test_import_locaties(self):

        # niet alle keys die nodig zijn
        data_clubs = [
            {
                "club_number": 1000,
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertEqual(stdout.getvalue().count("[ERROR] [FATAL] Verplichte sleutel"), 6)

        # club zonder locatie
        data_clubs = [
            {
                "club_number": settings.CRM_IMPORT_GEEN_LOCATIE[0],
                "has_disabled_facilities": False,
                "location_name": "Stad",
                "postal_code": None,
                "address": "Oude pijlweg 1\n1234 AB Doelstad\n",
                "latitude": None,
                "longitude": None,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue(stdout.getvalue() == '')

        # normale import
        data_clubs = [
            {
                "club_number": 1000,
                "has_disabled_facilities": True,
                "location_name": "Stad",
                "postal_code": None,
                "address": "Oude pijlweg 1\n1234 AB Doelstad\n",
                "latitude": None,
                "longitude": None,
            },
            # niet bestaande vereniging wordt overgeslagen
            {
                "club_number": 1001,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Nieuwe wedstrijdlocatie op adres" in stdout.getvalue())
        self.assertTrue("[INFO] Vereniging [1000] Grote Club gekoppeld aan locatie" in stdout.getvalue())

        # koppel de buitenbaar aan de vereniging
        self.loc.verenigingen.add(self.ver)

        # wijziging adres
        data_clubs = [
            {
                "club_number": 1000,
                "has_disabled_facilities": True,
                "location_name": "Stad",
                "postal_code": None,
                "address": "Oude pijlweg 1\n1234 AB Stad\n",
                "latitude": None,
                "longitude": None,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Nieuwe wedstrijdlocatie op adres" in stdout.getvalue())
        self.assertTrue("[INFO] Vereniging [1000] Grote Club ontkoppeld van locatie met adres" in stdout.getvalue())
        self.assertTrue("[INFO] Vereniging [1000] Grote Club gekoppeld aan locatie" in stdout.getvalue())

        # coverage: nog een keer (geen mutaties)
        l.importeer(data_clubs)

        # wijziging plaatsnaam
        data_clubs = [
            {
                "club_number": 1000,
                "has_disabled_facilities": True,
                "location_name": "Boogstad",
                "postal_code": None,
                "address": "Oude pijlweg 1\n1234 AB Stad\n",
                "latitude": None,
                "longitude": None,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Vereniging 1000: Aanpassing locatie plaats 'Stad' --> 'Boogstad'" in stdout.getvalue())

        # geen adres meer --> wedstrijdlocaties worden losgekoppeld
        data_clubs = [
            {
                "club_number": 1000,
                "has_disabled_facilities": True,
                "location_name": "Stad",
                "postal_code": None,
                "address": None,
                "latitude": None,
                "longitude": None,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Locatie 'Oude pijlweg 1" in stdout.getvalue())
        self.assertTrue("' ontkoppeld voor vereniging 1000" in stdout.getvalue())

        # ook geen plaatsnaam (location_name) meer
        # nieuw adres
        data_clubs = [
            {
                "club_number": 1000,
                "has_disabled_facilities": True,
                "location_name": None,
                "postal_code": None,
                "address": "hallo!",
                "latitude": None,
                "longitude": None,
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmLocaties(stdout, dryrun=False)
        l.zet_refs(self.ref_ver)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertFalse("[" in stdout.getvalue())

# end of file
