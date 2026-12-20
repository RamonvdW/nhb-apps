# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from django.core.management import call_command
from Mailer.models import MailQueue
from TestHelpers.e2ehelpers import E2EHelpers
import io


IMPORT_COMMAND = 'import_crm_json'
OPTION_DRY_RUN = '--dryrun'
OPTION_SIM = '--sim_now=2020-07-01'

TESTFILES_PATH = './ImportCRM/test-files/'

TESTFILE_NOT_EXISTING = TESTFILES_PATH + 'notexisting.json'             # noqa
TESTFILE_01_EMPTY = TESTFILES_PATH + 'testfile_01.json'
TESTFILE_02_INCOMPLETE = TESTFILES_PATH + 'testfile_02.json'
TESTFILE_04_UNICODE_ERROR = TESTFILES_PATH + 'testfile_04.json'
TESTFILE_05_MISSING_KEYS = TESTFILES_PATH + 'testfile_05.json'
TESTFILE_08_VER_MUTATIES = TESTFILES_PATH + 'testfile_08.json'
TESTFILE_22_CRASH = TESTFILES_PATH + 'testfile_22.json'


class TestImportCRMCliImportCrmJson(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, management commando import_crm_json """

    def setUp(self):
        pass

    def test_import_crm_json(self):
        # afhandelen niet bestaand bestand
        with self.assert_max_queries(20):
            f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                                 TESTFILE_NOT_EXISTING)

        self.assertTrue('[ERROR] Bestand kan niet gelezen worden' in f2.getvalue())

        # afhandelen slechte/lege JSON file
        with self.assert_max_queries(20):
            f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                                 TESTFILE_01_EMPTY)
        self.assertTrue('[ERROR] Probleem met het JSON formaat in bestand' in f2.getvalue())

        # onvolledige sleutels
        f1 = io.StringIO()
        f2 = io.StringIO()
        with self.assertRaises(SystemExit):
            call_command(IMPORT_COMMAND,
                         TESTFILE_02_INCOMPLETE,
                         stderr=f1,
                         stdout=f2)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertEqual(4, f2.getvalue().count('[ERROR] [FATAL] Verplichte sleutel'))
        self.assertTrue("[WARNING] Extra sleutel aanwezig in de 'top-level' data: ['hallo']" in f2.getvalue())

        # UnicodeDecodeError
        with self.assert_max_queries(20):
            f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                                 TESTFILE_04_UNICODE_ERROR)
        self.assertTrue(
            "[ERROR] Bestand heeft unicode problemen ('rawunicodeescape' codec can't decode bytes in position 180-181:"
            in f2.getvalue())

        # missing keys
        f1 = io.StringIO()
        f2 = io.StringIO()
        with self.assert_max_queries(20):
            f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                                 TESTFILE_05_MISSING_KEYS)

        self.assertTrue("[ERROR] Geen data voor top-level sleutel 'rayons'" in f2.getvalue())

        # dryrun
        with self.assert_max_queries(61):
            f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                                 TESTFILE_08_VER_MUTATIES,
                                                 OPTION_SIM,
                                                 OPTION_DRY_RUN)
        self.assertTrue("DRY RUN" in f2.getvalue())

        # slechte sim_now datum
        f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                             'x',
                                             '--sim_now=y-m-d')
        self.assertTrue("[ERROR] geen valide sim_now" in f2.getvalue())

        self.assertEqual(0, MailQueue.objects.count())

        f1 = io.StringIO()
        f2 = io.StringIO()
        with self.assertRaises(SystemExit):
            call_command(IMPORT_COMMAND,
                         OPTION_DRY_RUN,        # noodzakelijk voor de test
                         TESTFILE_22_CRASH,     # triggers crash
                         stderr=f1,
                         stdout=f2)
        # print('f1: %s' % f1.getvalue())
        self.assertTrue("[ERROR] Onverwachte fout (" in f1.getvalue())
        self.assertTrue("tijdens import_crm_json: crash test" in f1.getvalue())

        self.assertEqual(1, MailQueue.objects.count())

        # echte import
        f1, f2 = self.run_management_command(IMPORT_COMMAND,
                                             TESTFILE_08_VER_MUTATIES,
                                             OPTION_SIM)
        self.assertTrue('Samenvatting' in f2.getvalue())


# end of file
