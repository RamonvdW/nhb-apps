# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from Geo.models import Regio
from ImportCRM.operations import ImportCrmSpelden, ImportCrmSporters
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Sporter.models import Sporter
from Vereniging.models import Vereniging



class TestImportCRMOpImportSpelden(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_spelden """

    def setUp(self):
        """ initialisatie van de test case """

        # maak een test vereniging
        self.ver = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))

        self.sporter = Sporter.objects.create(
                        lid_nr=100001,
                        voornaam='',
                        achternaam='',
                        email='',
                        geboorte_datum='2000-01-01',
                        geslacht='M',
                        para_classificatie='',
                        sinds_datum='2000-01-01',
                        bij_vereniging=self.ver,
                        lid_tot_einde_jaar=1,
                        account=None)

        stdout = OutputBuffer()
        self.ref_sporters = ImportCrmSporters(stdout, True)

    def test_import_spelden(self):

        data_members = [
            # sporter zonder genoten spelden
            {
                "member_number": 100001,
            },
            # met spelden
            {
                "member_number": 100001,
                "skill_levels": [
                    {
                        # onbekende pascode
                        "date": "1990-01-01",
                        "skill_level_code": "TEST",         # pas code
                    },
                    {
                        # bekende speld
                        "date": "1990-01-01",
                        "skill_level_code": "R1000",
                    },
                    {
                        # bekende speld
                        "date": "1991-01-01",
                        "skill_level_code": "R1100",
                    },
                    {
                        # bekende speld
                        "date": "1992-01-01",
                        "skill_level_code": "R1200",
                    },
                    {
                        # slechte datum
                        "date": "1990-01-32",
                        "skill_level_code": "R1000",
                    },
                ]
            },
            # onbekende sporter (worden stilletjes overgeslagen)
            {
                "member_number": 9999,
            }
        ]

        stdout = OutputBuffer()
        l = ImportCrmSpelden(stdout, False)     # geen dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] Lid 100001 heeft toegekende speld met onbekende pascode 'TEST'" in stdout.getvalue())
        self.assertTrue("[ERROR] Lid 100001 heeft toegekende speld 'R1000' met slechte datum: '1990-01-32'" in stdout.getvalue())
        self.assertTrue("[INFO] Nieuwe speld toegekend aan lid 100001: 1990-01-01, 'R1000'" in stdout.getvalue())
        self.assertTrue("[INFO] Nieuwe speld toegekend aan lid 100001: 1991-01-01, 'R1100'" in stdout.getvalue())
        self.assertTrue("[INFO] Nieuwe speld toegekend aan lid 100001: 1992-01-01, 'R1200'" in stdout.getvalue())

        # verwijder een speld
        data_members = [
            {
                "member_number": 100001,
                "skill_levels": [
                    {
                        # nieuwe speld (met dryrun)
                        "date": "2020-01-01",
                        "skill_level_code": "GROEN24",
                    },
                    {
                        # bekende speld (R1100 voor R1000 voor betere coverage)
                        "date": "1991-01-01",
                        "skill_level_code": "R1100",
                    },
                    {
                        # bekende speld
                        "date": "1990-01-01",
                        "skill_level_code": "R1000",
                    },
                    # speld R1200 is verwijderd
                ]
            },
        ]

        stdout = OutputBuffer()
        l = ImportCrmSpelden(stdout, True)     # dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Toegekend speld is vervallen: lid=100001: R1200" in stdout.getvalue())

        stdout = OutputBuffer()
        l = ImportCrmSpelden(stdout, False)     # geen dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Toegekend speld is vervallen: lid=100001: R1200" in stdout.getvalue())

# end of file
