# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from Account.models import Account
from Geo.models import Regio
from ImportCRM.operations import ImportCrmSecretaris, ImportCrmVerenigingen, ImportCrmFuncties, ImportCrmSporters
from Sporter.models import Sporter
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from Vereniging.models import Vereniging, Secretaris


class TestImportCRMOpImportVerenigingen(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, operations module import_verenigingen """

    def setUp(self):
        """ initialisatie van de test case """

        # maak een test vereniging
        ver1 = Vereniging.objects.create(
                        ver_nr=1000,
                        naam="Grote Club",
                        regio=Regio.objects.get(pk=111))
        self.ver = ver1

        ver2 = Vereniging.objects.create(
                        ver_nr=1001,
                        naam="Andere Club",
                        regio=Regio.objects.get(pk=101))

        # maak de sporters aan
        self.account = Account.objects.create(username='100001',
                                              email_is_bevestigd=False,     # wordt later op True gezet
                                              bevestigde_email='user100001@test.not')

        self.sporter = Sporter.objects.create(
                        lid_nr=100001,
                        voornaam='',
                        achternaam='',
                        email='',
                        geboorte_datum='2000-01-01',
                        geslacht='M',
                        para_classificatie='',
                        sinds_datum='2000-01-01',
                        bij_vereniging=ver1,
                        lid_tot_einde_jaar=1,
                        account=self.account)

        Sporter.objects.create(
                        lid_nr=2,
                        voornaam='',
                        achternaam='',
                        email='',
                        geboorte_datum='2000-01-01',
                        geslacht='M',
                        para_classificatie='',
                        sinds_datum='2000-01-01',
                        bij_vereniging=ver2,
                        lid_tot_einde_jaar=1)

        stdout = OutputBuffer()
        self.ref_ver = ImportCrmVerenigingen(stdout, True)
        self.ref_functies = ImportCrmFuncties(stdout, False)  # False = niet dryrun (noodzakelijk!)
        self.ref_sporters = ImportCrmSporters(stdout, True)

    def test_import_verenigingen(self):

        # niet alle keys die nodig zijn
        data_clubs = [
            {
                "club_number": 1000,
                "member_until": "9999-12-31",
                "secretaris": [
                    {
                        "member_number": 100001,
                    },
                    {
                        "member_number": 2,     # niet van deze vereniging
                    },
                    {
                        "member_number": 3,     # niet te vinden
                    }
                ],
            },
            # afgemelde vereniging
            {
                "club_number": 1001,
                "member_until": "2020-02-02",  # afgemeld
            },
            # niet bestaande vereniging
            {
                "club_number": 1002,
                "member_until": "9999-12-31",
            },
        ]

        stdout = OutputBuffer()
        l = ImportCrmSecretaris(stdout, False)      # geen dryrun
        l.zet_refs(self.ref_ver, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[WARNING] Secretaris 2 is geen lid bij vereniging 1000" in stdout.getvalue())
        self.assertTrue("[ERROR] Kan secretaris 3 van vereniging 1000 niet vinden" in stdout.getvalue())
        self.assertTrue("[INFO] Vereniging 1000 secretarissen: geen --> 100001+2" in stdout.getvalue())

        sec = Secretaris.objects.prefetch_related('sporters').get(vereniging=self.ver)
        self.assertEqual(sec.sporters.count(), 2)

        # nog een keer --> geen mutaties, wel dry-run
        # maak de SEC functie aan
        sec_email = 'sec1000@test.not'
        self.ref_functies.maak_functies_voor_vereniging(self.ver, sec_email)

        stdout = OutputBuffer()
        l = ImportCrmSecretaris(stdout, True)       # dryrun
        l.zet_refs(self.ref_ver, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[WARNING] Secretaris 100001 van vereniging 1000 heeft nog geen bevestigd e-mailadres" in stdout.getvalue())

        # nog een keer, met bevestigde email
        self.account.email_is_bevestigd = True
        self.account.save()
        stdout = OutputBuffer()
        l = ImportCrmSecretaris(stdout, False)       # no dryrun
        l.zet_refs(self.ref_ver, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Secretaris 100001 van vereniging 1000 is gekoppeld aan SEC functie en krijgt een e-mail" in stdout.getvalue())

        # nog een keer --> geen mutatie4s
        self.account.email_is_bevestigd = True
        self.account.save()
        stdout = OutputBuffer()
        l = ImportCrmSecretaris(stdout, True)       # dryrun
        l.zet_refs(self.ref_ver, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)
        # print(stdout.getvalue())

        # ontkoppel alle SEC
        data_clubs = [
            {
                "club_number": 1000,
                "member_until": "9999-12-31",
                "secretaris": [],
            },
        ]
        stdout = OutputBuffer()
        l = ImportCrmSecretaris(stdout, True)      # dryrun
        l.zet_refs(self.ref_ver, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)
        # print(stdout.getvalue())
        self.assertTrue("[INFO] Vereniging 1000 secretarissen: 100001+2 --> geen" in stdout.getvalue())
        self.assertTrue("[INFO] Account 100001 wordt losgekoppeld van de rol Secretaris vereniging 1000" in stdout.getvalue())

        # nog een keer, zonder dryrun
        stdout = OutputBuffer()
        l = ImportCrmSecretaris(stdout, False)      # geen sdryrun
        l.zet_refs(self.ref_ver, self.ref_functies, self.ref_sporters)
        l.importeer(data_clubs)


# end of file
