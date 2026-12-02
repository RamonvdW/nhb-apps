# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.utils import timezone
from django.test import TestCase, override_settings
from DataApi.models import DataApiVereniging, DataApiLidmaatschap
from DataApi.operations import ImportHistCrmLidmaatschappen
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from datetime import timedelta


class TestDataApiImportHistCrmLms(E2EHelpers, TestCase):

    """ tests voor de DataApi applicatie, operations class ImportHistCrmLidmaatschappen """

    def setUp(self):
        self.dit_jaar = timezone.now().year
        self.vorig_jaar = self.dit_jaar - 1

    def test_lms(self):
        DRYRUN_ON = True
        DRYRUN_OFF = False

        DataApiVereniging.objects.create(
                ver_nr=1,
                naam='Grote club',
                aanmeld_datum='',
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='',
                lon='')

        # maak een afgemeld record aan
        DataApiLidmaatschap.objects.create(
                lid_nr=999999,
                ver_nr=1,
                aanmeld_datum='2000-01-01',
                afmeld_datum='2099-01-01',          # triggers count_gestopt
                geboorte_datum='1977-05-06',
                geslacht='M',
                land_iso='NZ',
                postcode='1')

        # maak een afgemeld record aan
        DataApiLidmaatschap.objects.create(
                lid_nr=999998,
                ver_nr=0,                           # wordt geteld als count_ver_null
                aanmeld_datum='2000-01-01',
                afmeld_datum='',
                geboorte_datum='1977-05-06',
                geslacht='M',
                land_iso='NZ',
                postcode='1')

        out = OutputBuffer()
        v = ImportHistCrmLidmaatschappen(out, DRYRUN_ON)
        self.assertEqual(v.count_gestopt, 1)
        self.assertEqual(v.count_actief, 0)
        self.assertEqual(v.count_ver_null, 1)

        data = [
            {   # skip member
                'club_number': None,
                'club_prev_number': None,
                'member_number': settings.CRM_IMPORT_SKIP_MEMBERS[0],
                'member_from': None,
                'member_club_from': None,
                'member_club_until': None,
                'member_club_prev_from': None,
                'member_club_prev_until': None,
                'gender': 'M',
                'birthday': '2001-03-20',
                'postal_code': '1111AA',
                'iso_abbr': 'NL',
                'date_of_death': None,
            },
            {   # niet lid bij een vereniging
                'club_number': None,
                'club_prev_number': None,
                'member_number': 100001,
                'member_from': None,
                'member_club_from': None,
                'member_club_until': '9999-12-31',
                'member_club_prev_from': None,
                'member_club_prev_until': None,
                'gender': 'F',                  # wordt omgezet in V
                'birthday': '2001-03-20',
                'postal_code': '',              # speciale postcode case
                'iso_abbr': '',                 # wordt omgezet in NL
                'date_of_death': '2022-14-02',  # bad date
            },
            {   # overleden, nog lid
                'club_number': 1,
                'club_prev_number': 1,
                'member_number': 100002,
                'member_from': None,
                'member_club_from': '2001-03-19',
                'member_club_until': '9999-12-31',
                'member_club_prev_from': '2020-01-01',
                'member_club_prev_until': None,
                'gender': 'M',
                'birthday': '2001-03-20',
                'postal_code': '1234AA',
                'iso_abbr': 'NL',
                'date_of_death': '2022-02-02',
            },
            {  # overleden, afgemeld
                'club_number': 1,
                'club_prev_number': 1,
                'member_number': 100003,
                'member_from': None,
                'member_club_from': '2022-01-01',
                'member_club_until': '2022-12-31',
                'member_club_prev_from': '2001-03-19',
                'member_club_prev_until': '2020-12-31',
                'gender': 'V',
                'birthday': '2001-03-20',
                'postal_code': '1234',
                'iso_abbr': 'BE',               # speciale case postcode
                'date_of_death': '2022-02-02',
            },
            {   # bad input
                'club_number': 1,
                'club_prev_number': None,
                'member_number': 100004,
                'member_from': '2001-03-19',
                'member_club_from': None,       # bad
                'member_club_until': '2022-02-02',
                'member_club_prev_from': None,
                'member_club_prev_until': None,
                'gender': 'M',
                'birthday': '2001-03-20',
                'postal_code': '1234',          # bad postcode
                'location_name': 'Boogstad',
                'iso_abbr': 'NL',
                'date_of_death': '2022-02-02',
            },
            {   # bad input
                'club_number': 2,               # onbekende vereniging
                'club_prev_number': None,
                'member_number': 100005,
                'member_from': '2001-03-19',
                'member_club_from': '2020-01-01',
                'member_club_until': '2022-02-02',
                'member_club_prev_from': None,
                'member_club_prev_until': None,
                'gender': 'M',
                'birthday': '2001-03-20',
                'postal_code': '1234AA',
                'location_name': 'Boogstad',
                'iso_abbr': 'NL',
                'date_of_death': '2022-02-02',
            },
            {   # echt lid
                'club_number': 1,
                'club_prev_number': 1,
                'member_number': 100006,
                'member_from': '2001-03-19',
                'member_club_from': '%s-01-01' % self.dit_jaar,
                'member_club_until': '9999-12-31',
                'member_club_prev_from': '%s-01-01' % self.vorig_jaar,
                'member_club_prev_until': '%s-10-31' % self.vorig_jaar,
                'gender': 'M',
                'birthday': '2001-03-20',
                'postal_code': '1234AA',
                'location_name': 'Boogstad',
                'iso_abbr': 'NL',
                'date_of_death': None,
            },
        ]

        # met dry-run
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertTrue("[ERROR] Lid 100001 heeft geen valide datum van overlijden: '2022-14-02'" in out.getvalue())
        self.assertTrue("[ERROR] Lid 100002 heeft datum overlijden=2022-02-02 maar is nog lid" in out.getvalue())
        self.assertTrue("[ERROR] Lid 100002 prev ver 1: ontbreekt prev datum 2020-01-01, None" in out.getvalue())
        self.assertTrue("[INFO] Nieuw lms: Lid 100002 [2001-03-20 M 1234AA NL] ver 1 van 2001-03-19 tot ''" in out.getvalue())
        self.assertTrue("[WARNING] Lid 100004 uit plaats Boogstad, land NL heeft postcode '1234'" in out.getvalue())
        self.assertTrue("[ERROR] Lid 100004 bij ver 1 heeft member_club_from = None" in out.getvalue())
        self.assertTrue("[INFO] Einde lms: Lid 100006 [2001-03-20 M 1234AA NL] ver 1 van " in out.getvalue())
        self.assertTrue("[INFO] Nieuw lms: Lid 100006 [2001-03-20 M 1234AA NL] ver 1 van " in out.getvalue())
        self.assertTrue("[INFO] Einde lms: Lid 999998 [1977-05-06 M 1 NZ] ver 0 van 2000-01-01 tot " in out.getvalue())

        # geen dry-run
        out = OutputBuffer()
        v = ImportHistCrmLidmaatschappen(out, DRYRUN_OFF)
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertEqual(v.count_gestopt, 3)
        self.assertEqual(v.count_actief, 2)
        self.assertEqual(v.count_ver_null, 1)

        # mutaties
        out = OutputBuffer()
        v = ImportHistCrmLidmaatschappen(out, DRYRUN_ON)

        # alleen lid 100002 en 100006 zijn actief, de rest is afgemeld
        data = [
            {
                'club_number': 1,
                'club_prev_number': 1,
                'member_number': 100002,
                'member_from': None,
                'member_club_from': '2022-01-01',
                'member_club_until': None,
                'member_club_prev_from': '2010-01-01',
                'member_club_prev_until': '2010-12-31',
                'gender': 'V',
                'birthday': '2001-03-21',
                'postal_code': '1234',          # anonimisatie wordt voorkomen
                'iso_abbr': 'NL',
                'date_of_death': '2022-02-02',
            },
            {   # postcode correctie, ook historisch wordt aangepast
                'club_number': 1,
                'club_prev_number': 1,
                'member_number': 100006,
                'member_from': '2001-03-19',
                'member_club_from': '%s-01-01' % self.dit_jaar,
                'member_club_until': '9999-12-31',
                'member_club_prev_from': '%s-01-01' % self.vorig_jaar,
                'member_club_prev_until': '%s-10-31' % self.vorig_jaar,
                'gender': 'M',
                'birthday': '2001-03-20',
                'postal_code': '1243BB',        # wordt retroactief doorgevoerd
                'location_name': 'Boogstad',
                'iso_abbr': 'NZ',               # wordt retroactief doorgevoerd
                'date_of_death': None,
            },
        ]

        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertTrue("[WARNING] Geboortedatum aangepast naar 2001-03-21 (was Lid 100002 [2001-03-20 M 1234AA NL] ver 1 van 2001-03-19 tot '')" in out.getvalue())
        self.assertTrue("[INFO] Geslacht aangepast naar V (was Lid 100002 [2001-03-21 M 1234AA NL] ver 1 van 2001-03-19 tot '')" in out.getvalue())
        self.assertTrue("[INFO] Postcode aanpassing van 1234AA naar 1234 voorkomen voor Lid 100002 [2001-03-21 V 1234AA NL] ver 1 van 2001-03-19 tot ''" in out.getvalue())
        self.assertTrue("[INFO] Postcode aangepast: Lid 100006 [2001-03-20 M 1234AA NL] ver 1 van 2026-01-01 tot '' naar 1243BB" in out.getvalue())
        self.assertTrue("[INFO] Postcode retroactief aangepast: Lid 100006 [2001-03-20 M 1234AA NL] ver 1 van 2025-01-01 tot 2025-10-31 naar 1243BB" in out.getvalue())
        self.assertTrue("[INFO] Land code aangepast naar NZ (was Lid 100006 [2001-03-20 M 1243BB NL] ver 1 van 2026-01-01 tot '')" in out.getvalue())
        self.assertTrue("[INFO] Land code aangepast naar NZ (was Lid 100006 [2001-03-20 M 1243BB NL] ver 1 van 2026-01-01 tot '')" in out.getvalue())

        # geen dry-run
        out = OutputBuffer()
        v = ImportHistCrmLidmaatschappen(out, DRYRUN_OFF)
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertEqual(v.count_gestopt, 3)
        self.assertEqual(v.count_actief, 2)
        self.assertEqual(v.count_ver_null, 0)       # is nu geteld as afgemeld

        # nog een keer, dan zijn er geen wijzigingen
        out = OutputBuffer()
        v = ImportHistCrmLidmaatschappen(out, DRYRUN_OFF)
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertEqual(v.count_wijzigingen, 0)


# end of file
