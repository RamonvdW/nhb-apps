# -*- coding: utf-8 -*-

#  Copyright (c) 2025-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from ImportCRM.models import ImportLimieten
from Mailer.models import MailQueue
from TestHelpers.e2ehelpers import E2EHelpers

DIFF_CRM_JSONS_COMMAND = 'diff_crm_jsons'

TESTFILES_PATH = './ImportCRM/test-files/'

TESTFILE_NOT_EXISTING = TESTFILES_PATH + 'notexisting.json'             # noqa
TESTFILE_01_EMPTY = TESTFILES_PATH + 'testfile_01.json'
TESTFILE_02_INCOMPLETE = TESTFILES_PATH + 'testfile_02.json'
TESTFILE_03_BASE_DATA = TESTFILES_PATH + 'testfile_03.json'
TESTFILE_04_UNICODE_ERROR = TESTFILES_PATH + 'testfile_04.json'
TESTFILE_07_NO_CLUBS = TESTFILES_PATH + 'testfile_07.json'
TESTFILE_09_LID_MUTATIES = TESTFILES_PATH + 'testfile_09.json'
TESTFILE_19_STR_NOT_NR = TESTFILES_PATH + 'testfile_19.json'
TESTFILE_22_CRASH = TESTFILES_PATH + 'testfile_22.json'
TESTFILE_23_DIPLOMA = TESTFILES_PATH + 'testfile_23.json'


class TestImportCRMCliDiffCrmJson(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, management commando diff_crm_jsons """

    def test_diff_jsons(self):
        # afhandelen niet bestaand bestand
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_NOT_EXISTING,
                                             TESTFILE_NOT_EXISTING,
                                             report_exit_code=False)
        self.assertTrue(f1.getvalue().startswith('[ERROR] Bestand kan niet gelezen worden'))
        self.assertTrue('[TEST] Management command raised SpecificExitCode(3)' in f1.getvalue())

        # afhandelen slechte/lege JSON file
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_01_EMPTY,
                                             TESTFILE_01_EMPTY,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue(f1.getvalue().startswith('[ERROR] Probleem met het JSON formaat in bestand'))
        self.assertTrue('[TEST] Management command raised SpecificExitCode(3)' in f1.getvalue())

        # UnicodeDecodeError
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_04_UNICODE_ERROR,
                                             TESTFILE_04_UNICODE_ERROR,
                                             report_exit_code=False)
        self.assertTrue(
            "[ERROR] Bestand heeft unicode problemen ('rawunicodeescape' codec can't decode bytes in position 180-181:"
            in f1.getvalue())
        self.assertTrue('[TEST] Management command raised SpecificExitCode(3)' in f1.getvalue())

        # missing mandatory keys
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_02_INCOMPLETE,
                                             TESTFILE_02_INCOMPLETE,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue('[ERROR] [FATAL] Verplichte sleutel' in f1.getvalue())
        self.assertTrue('[TEST] Management command raised SpecificExitCode(3)' in f1.getvalue())

        # echte verschillen
        limieten = ImportLimieten.objects.first()
        MailQueue.objects.all().delete()

        # te veel member changes
        limieten.use_limits = True
        limieten.max_member_changes = 1
        limieten.max_club_changes = 1
        limieten.save()
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_19_STR_NOT_NR,
                                             TESTFILE_23_DIPLOMA,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue('[ERROR] Too many member changes! (limit: 1)' in f1.getvalue())
        self.assertTrue('[ERROR] Too many club changes! (limit: 1)' in f1.getvalue())
        self.assertTrue('[TEST] Management command raised SpecificExitCode(2)' in f1.getvalue())

        # te veel club changes
        limieten.max_member_changes = 50
        limieten.max_club_changes = 1
        limieten.save()
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_03_BASE_DATA,
                                             TESTFILE_09_LID_MUTATIES,
                                             report_exit_code=False)
        self.assertTrue('[ERROR] Too many club changes! (limit: 1)' in f1.getvalue())
        self.assertTrue('[TEST] Management command raised SpecificExitCode(2)' in f1.getvalue())

        # member changes
        limieten.max_member_changes = 50
        limieten.max_club_changes = 50
        limieten.save()
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_03_BASE_DATA,
                                             TESTFILE_09_LID_MUTATIES,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue(f1.getvalue() == '')
        self.assertTrue('   club_changes: 9' in f2.getvalue())
        self.assertTrue('   member_changes: 39' in f2.getvalue())

        # geen clubs
        limieten.max_member_changes = 10
        limieten.max_club_changes = 10
        limieten.save()
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_07_NO_CLUBS,
                                             TESTFILE_07_NO_CLUBS,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue("[ERROR] Geen data voor top-level sleutel 'clubs'" in f1.getvalue())
        self.assertTrue('[TEST] Management command raised SpecificExitCode(3)' in f1.getvalue())

        # geen limieten
        limieten.use_limits = False
        limieten.save()
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_03_BASE_DATA,
                                             TESTFILE_09_LID_MUTATIES)
        # geen exception
        self.assertTrue('[WARNING] Limieten zijn uitgeschakeld' in f2.getvalue())

        # crash
        self.assertEqual(MailQueue.objects.count(), 3)
        f1, f2 = self.run_management_command(DIFF_CRM_JSONS_COMMAND,
                                             TESTFILE_22_CRASH,
                                             TESTFILE_22_CRASH,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue('[TEST] Management command raised SpecificExitCode(1)' in f1.getvalue())
        self.assertTrue('[WARNING] Stuur crash mail naar ontwikkelaar' in f2.getvalue())

        # mail = MailQueue.objects.first()
        # print(mail.mail_text)
        self.assertEqual(MailQueue.objects.count(), 4)

# end of file
