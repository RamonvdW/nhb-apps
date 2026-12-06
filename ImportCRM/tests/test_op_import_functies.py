# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from Account.models import Account
from Geo.models import Regio
from ImportCRM.operations import ImportCrmFuncties, ImportCrmVerenigingen, ImportCrmSecretaris, ImportCrmSporters
from Sporter.models import Sporter
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Vereniging.models import Vereniging, Secretaris


class TestImportCRMOpImportFuncties(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_verenigingen """

    def setUp(self):
        """ initialisatie van de test case """

        stdout = OutputBuffer()
        self.ref_ver = ImportCrmVerenigingen(stdout, True)
        self.ref_sec = ImportCrmSecretaris(stdout, True)
        self.ref_sporters = ImportCrmSporters(stdout, True)

    def test_import_functies(self):

        # vereniging bestaat niet
        data_clubs = [
            # actieve vereniging
            {
                "club_number": 1000,
                "member_until": "9999-12-31",
                "member_admins": [
                    {
                        "member_number": 1,
                    },
                    {
                        "member_number": 2,     # lid van andere vereniging
                    }
                ]
            },
            # afgemelde vereniging
            {
                "club_number": 1001,
                "member_until": "2000-01-01",
            }
        ]

        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, True)     # True = dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] {import_leden_admins} Kan vereniging 1000 niet terugvinden" in stdout.getvalue())

        # maak de vereniging en probeer opnieuw
        ver = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))

        # maak de vereniging en probeer opnieuw
        ver2 = Vereniging.objects.create(
                        ver_nr=1001,
                        naam="Kleine Club",
                        regio=Regio.objects.get(pk=111))

        # cache opnieuw laten vullen
        self.ref_ver = ImportCrmVerenigingen(stdout, True)

        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, True)     # True = dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] Kan functie LA niet vinden voor vereniging 1000" in stdout.getvalue())

        # maak de functies
        l.maak_functies_voor_vereniging(ver, 'sec1000@test.not')       # dryrun
        l = ImportCrmFuncties(stdout, False)        # False = geen dryrun
        l.maak_functies_voor_vereniging(ver, 'sec1000@test.not')
        l.maak_functies_voor_vereniging(ver, 'Sec1000@test.not')
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Wijziging van secretaris email voor vereniging 1000:" in stdout.getvalue())

        # opnieuw, nu is de functie LA aanwezig
        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, True)     # True = dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[ERROR] Kan member admin lid 1 van vereniging 1000 niet vinden" in stdout.getvalue())

        # maak de sporters aan
        sporter = Sporter.objects.create(
                        lid_nr=1,
                        voornaam='',
                        achternaam='',
                        email='',
                        geboorte_datum='2000-01-01',
                        geslacht='M',
                        para_classificatie='',
                        sinds_datum='2000-01-01',
                        bij_vereniging=self.ref_ver.vind_vereniging(1000),
                        lid_tot_einde_jaar=1)

        Sporter.objects.create(
                        lid_nr=2,
                        voornaam='',
                        achternaam='',
                        email='',
                        geboorte_datum='2000-01-01',
                        geslacht='M',
                        para_classificatie='',
                        sinds_datum='2000-01-01',
                        bij_vereniging=self.ref_ver.vind_vereniging(1001),
                        lid_tot_einde_jaar=1)

        # cache opnieuw laten vullen
        self.ref_sporters = ImportCrmSporters(stdout, True)

        # opnieuw, nu is de sporter aanwezig
        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, True)     # True = dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[WARNING] Member admin lid 2 is geen lid bij vereniging 1000" in stdout.getvalue())

        # geef de sporter ook nog een account
        sporter.account = Account.objects.create(username='sporter1')
        sporter.save()

        # cache opnieuw laten vullen
        self.ref_sporters = ImportCrmSporters(stdout, True)

        # opnieuw, nu is de sporter aanwezig
        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, True)        # dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Vereniging 1000 member admins: geen --> 1" in stdout.getvalue())

        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, False)        # geen dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)

        # maak de sporter ook secretaris
        sec = Secretaris.objects.create(vereniging=ver)
        sec.sporters.add(sporter)

        # cache opnieuw laten vullen
        self.ref_sec = ImportCrmSecretaris(stdout, True)

        stdout = OutputBuffer()
        l = ImportCrmFuncties(stdout, True)        # dryrun
        l.zet_refs(self.ref_ver, self.ref_sec, self.ref_sporters)
        l.importeer_leden_admins(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Vereniging 1000 member admins: sporter1 --> geen" in stdout.getvalue())

# end of file
