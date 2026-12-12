# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.test import TestCase
from Geo.models import Regio
from ImportCRM.operations import ImportCrmOpleidingen, ImportCrmSporters
from Opleiding.definities import CODE_SR_VER, CODE_SR_BOND, CODE_SR_INTERNATIONAAL, CODE_SR_IN_OPLEIDING
from Opleiding.models import OpleidingDiploma
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Sporter.models import Sporter
from Vereniging.models import Vereniging



class TestImportCRMOpImportOpleidingen(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_opleidingen """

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

    def test_import_opleidingen(self):

        data_members = [
            # sporter zonder genoten opleidingen
            {
                "member_number": 100001,
            },
            # met opleidingen
            {
                "member_number": 100001,
                "educations": [
                    # onbekende code
                    {
                        "code": 1,
                    },
                    # opleiding is verlopen (heeft einddatum geldigheid)
                    {
                        "code": settings.OPLEIDING_CODES[0][0],
                        "date_start": "2020-01-01",
                        "date_stop": "2020-01-31",
                    },
                    # opleiding nog niet verlopen
                    {
                        "code": settings.OPLEIDING_CODES[0][0],
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # dubbele code
                    {
                        "code": settings.OPLEIDING_CODES[0][0],
                        "date_start": "2022-01-01",
                        "date_stop": "9999-12-31",
                    }
                ]
            },
            # onbekende sporter (worden stilletjes overgeslagen)
            {
                "member_number": 9999,
            }
        ]

        OpleidingDiploma.objects.all().delete()

        stdout = OutputBuffer()
        l = ImportCrmOpleidingen(stdout, False)     # geen dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)
        # print(stdout.getvalue())
        self.assertTrue("[WARNING] Opleiding code 1 is niet bekend (1 keer in gebruik)" in stdout.getvalue())
        self.assertTrue("[WARNING] Lid 100001 heeft een dubbele opleiding: code" in stdout.getvalue())

        # controleer dat de diploma opgeslagen is
        self.assertEqual(OpleidingDiploma.objects.count(), 1)
        diploma = OpleidingDiploma.objects.first()
        assert diploma
        self.assertIsNotNone(diploma.sporter)
        self.assertEqual(diploma.sporter.lid_nr, self.sporter.lid_nr)
        self.assertEqual(diploma.code, settings.OPLEIDING_CODES[0][0])
        self.assertEqual(str(diploma.datum_begin), '2020-01-01')

        # nog een keer --> geen mutaties
        stdout = OutputBuffer()
        l = ImportCrmOpleidingen(stdout, True)      # wel dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)

        # mutaties
        diploma.beschrijving = ''
        diploma.datum_begin = '2020-01-02'
        diploma.save()

        data_members = [
            {
                "member_number": 100001,
                "educations": [
                    # opleiding nog niet verlopen
                    {
                        "code": settings.OPLEIDING_CODES[0][0],
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # SR3
                    {
                        "code": CODE_SR_VER,
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # SR4
                    {
                        "code": CODE_SR_BOND,
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # SR5
                    {
                        "code": CODE_SR_INTERNATIONAAL,
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # SR4 na SR5
                    {
                        "code": CODE_SR_BOND,
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # SR3 na SR4/5
                    {
                        "code": CODE_SR_VER,
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                    # SR0
                    {
                        "code": CODE_SR_IN_OPLEIDING,
                        "date_start": "2020-01-01",
                        "date_stop": "9999-12-31",
                    },
                ]
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmOpleidingen(stdout, False)     # geen dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)


        # variant: sporter is geen actief lid
        self.ref_sporters._cache_sporter[100001].is_actief_lid = False
        stdout = OutputBuffer()
        l = ImportCrmOpleidingen(stdout, True)      # wel dryrun
        l.zet_refs(self.ref_sporters)
        l.importeer(data_members)

# end of file
