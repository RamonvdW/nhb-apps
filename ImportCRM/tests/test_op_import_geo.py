# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from ImportCRM.operations import ImportCrmGeo
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer


class TestImportCRMOpImportGeo(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_geo """

    def setUp(self):
        """ initialisatie van de test case """
        pass

    def test_import_geo_rayons(self):

        # niet alle keys die nodig zijn
        data_geo_bad = [
            {
                "club_number": 1000,
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmGeo(stdout, dryrun=False)
        l.importeer_rayons(data_geo_bad)
        l.importeer_regios(data_geo_bad)
        # print(stdout.getvalue())
        self.assertEqual(stdout.getvalue().count('[ERROR] [FATAL] Verplichte sleutel'), 5)

        data_rayons = [
            {
                "rayon_number": 1,
                "name": "Eerste Rayon",
            },
            {
                "rayon_number": "bad",
                "name": "bad",
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmGeo(stdout, dryrun=True)      # True = dry run
        l.importeer_rayons(data_rayons)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Wijziging naam rayon 1: 'Rayon 1' --> 'Eerste Rayon'" in stdout.getvalue())

        # nog een keer: geen wijzigingen
        l.importeer_rayons(data_rayons)

        # zonder dry-run
        l = ImportCrmGeo(stdout, dryrun=False)
        l.importeer_rayons(data_rayons)

        data_regios = [
            {
                "region_number": 101,
                "rayon_number": 1,
                "name": "Eerste Regio",
            },
            {
                "region_number": "bad",
                "rayon_number": 1,
                "name": "bad",
            }
        ]
        stdout = OutputBuffer()
        l = ImportCrmGeo(stdout, dryrun=True)      # True = dry run
        l.importeer_regios(data_regios)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Wijziging naam regio 101: 'Regio 101' --> 'Eerste Regio'" in stdout.getvalue())

        # nog een keer: geen wijzigingen
        l.importeer_regios(data_regios)

        # zonder dry-run
        l = ImportCrmGeo(stdout, dryrun=False)
        l.importeer_regios(data_regios)

# end of file
