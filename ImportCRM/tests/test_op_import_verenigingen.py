# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from Geo.models import Regio
from ImportCRM.operations import ImportCrmVerenigingen, ImportCrmGeo, ImportCrmFuncties, ImportCrmSporters
from Locatie.definities import BAAN_TYPE_BUITEN
from Locatie.models import WedstrijdLocatie
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Vereniging.models import Vereniging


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
        self.ref_geo = ImportCrmGeo(stdout, True)
        self.ref_sporters = ImportCrmSporters(stdout, True)
        self.ref_functies = ImportCrmFuncties(stdout, True)

    def test_import_verenigingen(self):

        # niet alle keys die nodig zijn
        data_clubs = [
            {
                "club_number": 1000,
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmVerenigingen(stdout, False)
        l.zet_refs(self.ref_geo, self.ref_functies, self.ref_sporters)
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
                "website": None,
                "address": "",
                "location_name": "Boogstad",
                "phone_business": None,
                "coc_number": "12345678",
                "iban": None,
                "bic": None,
                "member_from": "2000-01-01",
                "member_until": "9999-12-31",
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmVerenigingen(stdout, False)
        l.zet_refs(self.ref_geo, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue('[WARNING] Vereniging 1000 heeft geen adres' in stdout.getvalue())
        self.assertEqual(stdout.getvalue().count('[INFO] Wijziging van '), 6)  # regio, naam, plaats, kvk, email, vanaf
        self.assertTrue('[INFO] Vereniging [1368] Tijdelijk is verwijderd' in stdout.getvalue())


# end of file
