# -*- coding: utf-8 -*-

#  Copyright (c) 2025-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from django.core.management import call_command
from TestHelpers.e2ehelpers import E2EHelpers
import io

DUMP_EDUCATIONS_COMMAND = 'dump_educations'

TESTFILES_PATH = './ImportCRM/test-files/'

TESTFILE_NOT_EXISTING = TESTFILES_PATH + 'notexisting.json'             # noqa
TESTFILE_01_EMPTY = TESTFILES_PATH + 'testfile_01.json'
TESTFILE_02_INCOMPLETE = TESTFILES_PATH + 'testfile_02.json'
TESTFILE_04_UNICODE_ERROR = TESTFILES_PATH + 'testfile_04.json'
TESTFILE_19_STR_NOT_NR = TESTFILES_PATH + 'testfile_19.json'
TESTFILE_23_DIPLOMA = TESTFILES_PATH + 'testfile_23.json'


class TestImportCRMCliDumpEducations(E2EHelpers, TestCase):

    """ tests voor de ImportCRM applicatie, management commando dump_educations """

    def test_dump_educations(self):
        # afhandelen niet bestaand bestand
        f1, f2 = self.run_management_command(DUMP_EDUCATIONS_COMMAND,
                                             TESTFILE_NOT_EXISTING)
        self.assertTrue(f1.getvalue().startswith('[ERROR] Bestand kan niet gelezen worden'))
        # self.assertEqual(f2.getvalue(), '')

        # afhandelen slechte/lege JSON file
        f1, f2 = self.run_management_command(DUMP_EDUCATIONS_COMMAND,
                                             TESTFILE_01_EMPTY)
        self.assertTrue(f1.getvalue().startswith('[ERROR] Probleem met het JSON formaat in bestand'))
        # self.assertEqual(f2.getvalue(), '')

        # UnicodeDecodeError
        f1, f2 = self.run_management_command(DUMP_EDUCATIONS_COMMAND,
                                             TESTFILE_04_UNICODE_ERROR,
                                             report_exit_code=False)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())
        self.assertTrue("[ERROR] Bestand heeft unicode problemen ('rawunicodeescape'" in f1.getvalue())
        self.assertEqual(f2.getvalue(), '')

        # controleer dat de import tegen niet-nummers kan
        f1, f2 = self.run_management_command(DUMP_EDUCATIONS_COMMAND,
                                             TESTFILE_19_STR_NOT_NR)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())

        # mandatory keys ontbreken
        f1 = io.StringIO()
        f2 = io.StringIO()
        with self.assertRaises(SystemExit):
            call_command(DUMP_EDUCATIONS_COMMAND,
                         TESTFILE_02_INCOMPLETE,  # triggers crash
                         stderr=f1,  # noodzakelijk voor de test!
                         stdout=f2)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())

        # echte output
        with self.assert_max_queries(20):
            f1, f2 = self.run_management_command(DUMP_EDUCATIONS_COMMAND,
                                                 TESTFILE_23_DIPLOMA)
        # print("f1: %s" % f1.getvalue())
        # print("f2: %s" % f2.getvalue())

# end of file
