# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.test import TestCase
from django.utils import timezone
from DataApi.models import DataApiVereniging
from DataApi.operations import ImportHistCrmVerenigingen
from TestHelpers.e2ehelpers import E2EHelpers, OutputBuffer
from datetime import timedelta


class TestDataApiImportHistCrmVer(E2EHelpers, TestCase):

    """ tests voor de DataApi applicatie, operations class ImportHistCrmVerenigingen """

    def setUp(self):
        afmeld_datum = timezone.now() - timedelta(days=30)
        self.afmeld_datum_str = afmeld_datum.strftime('%Y-%m-%d')

    def test_mutaties(self):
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

        DataApiVereniging.objects.create(
                ver_nr=2,
                naam='Kleine club',
                aanmeld_datum='1990-01-01',
                afmeld_datum='ja',              # wordt ongedaan gemaakt
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='1',
                lon='2')

        DataApiVereniging.objects.create(
                ver_nr=3,
                naam='Tussen Club',
                aanmeld_datum='1990-01-01',
                afmeld_datum='',
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='1',
                lon='2')

        out = OutputBuffer()
        v = ImportHistCrmVerenigingen(out, True)
        self.assertEqual(v.count_gestopt, 1)
        self.assertEqual(v.count_actief, 2)

        data = [
            {
                'club_number': '1',
                'prefix': 'De',
                'name': 'Grote Club',
                'address': 'Pijlstraat 7\n1111AA Boogstad',
                'postal_code': '1111AA',
                'location_name': 'Boogstad',
                'coc_number': '12345678',
                'iso_abbr': 'NL',
                'latitude': '12',                   # '' -> '12' wordt niet gerapporteerd
                'longitude': '34',                  # '' -> '34' wordt niet gerapporteerd
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
            {
                'club_number': '2',
                'prefix': '',
                'name': 'Kleine Club',
                'address': '',
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'coc_number': None,
                'latitude': '11',                   # '1' --> '11' wordt gerapporteerd
                'longitude': '22',                  # '2' --> '22' wordt gerapporteerd'
                'member_from': '1991-01-01',        # mutatie
                'member_until': '2100-12-31',       # toekomstige afmelding
            },
            {
                # afmelding
                'club_number': '3',
                'prefix': '',
                'name': 'Tussen Club',
                'address': '',
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'coc_number': None,
                'latitude': '1',
                'longitude': '2',
                'member_from': '1990-01-01',
                'member_until': self.afmeld_datum_str,
            },
            {
                # nieuwe club
                'club_number': '4',
                'prefix': '',
                'name': 'Nieuwe Club',
                'address': '',
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'coc_number': None,
                'latitude': '',
                'longitude': '',
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
        ]

        # intentie, want dry-run
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertTrue("[INFO] Vereniging 2 wijziging lat: '1' --> '11'" in out.getvalue())
        self.assertTrue("[INFO] Vereniging 2 wijziging lon: '2' --> '22'" in out.getvalue())
        self.assertFalse("' --> '12'" in out.getvalue())

        # nu echt importeren
        out = OutputBuffer()
        v = ImportHistCrmVerenigingen(out, False)
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())

        ver = DataApiVereniging.objects.get(ver_nr=1)
        self.assertEqual(ver.naam, 'De Grote Club')
        self.assertEqual(ver.straatnaam, 'Pijlstraat')
        self.assertEqual(ver.huisnummer, 7)
        self.assertEqual(ver.postcode, '1111AA')
        self.assertEqual(ver.plaats, 'Boogstad')
        self.assertEqual(ver.lat, '12')
        self.assertEqual(ver.lon, '34')

        ver = DataApiVereniging.objects.get(ver_nr=2)
        self.assertEqual(ver.afmeld_datum, '')

        # nog een keer importeren geeft nul mutaties
        out = OutputBuffer()
        v = ImportHistCrmVerenigingen(out, False)
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertEqual(v.count_wijzigingen, 0)

    def test_bad(self):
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

        DataApiVereniging.objects.create(
                ver_nr=2,
                naam='Kleine club',
                aanmeld_datum='',
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='',
                lon='')

        DataApiVereniging.objects.create(
                ver_nr=3,
                naam='Andere club',
                aanmeld_datum='',
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='',
                lon='')

        DataApiVereniging.objects.create(
                ver_nr=4,
                naam='Laatste club',
                aanmeld_datum='',
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='',
                lon='')

        DataApiVereniging.objects.create(
                ver_nr=5,
                naam='Allelaatste club',
                aanmeld_datum='',
                straatnaam='',
                huisnummer=0,
                postcode='',
                plaats='',
                lat='',
                lon='')

        out = OutputBuffer()
        v = ImportHistCrmVerenigingen(out, True)

        data = [
            {
                'club_number': 'krak',
                'prefix': '',
                'name': '',
                'address': '',
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'coc_number': None,
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
            {
                'club_number': '1',
                'prefix': '',
                'name': 'Grote club',
                'address': 'Maar 1 regel',
                'coc_number': 'bad',
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
            {
                'club_number': '2',
                'prefix': '',
                'name': 'Kleine club',
                'address': '7e Doelpakstraat 7\nX',    # twee keer "huisnummer"
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'coc_number': None,
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
            {
                'club_number': '3',
                'prefix': '',
                'name': 'Andere club',
                'address': 'Doelpakstraat\nX',         # geen huisnummer
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'coc_number': None,
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
            {
                'club_number': '4',
                'prefix': '',
                'name': 'Laatste club',
                'address': 'Doelpakstraat\nX',          # wordt niet gerapporteerd
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'coc_number': None,
                'member_from': '1990-01-01',
                'member_until': self.afmeld_datum_str,
            },
            {
                'club_number': '5',
                'prefix': '',
                'name': 'Allerlaatste club',
                'address': 'Haarlem\n',                 # wordt niet gerapporteerd
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'coc_number': None,
                'member_from': '1990-01-01',
                'member_until': self.afmeld_datum_str,
            },
        ]

        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertTrue("[ERROR] Geen valide verenigingsnummer: 'krak'" in out.getvalue())
        self.assertTrue("[ERROR] Vereniging 1 adres bestaat niet uit 2 regels:" in out.getvalue())
        self.assertTrue("[WARNING] Vereniging 1 KvK nummer 'bad' moet 8 cijfers bevatten" in out.getvalue())
        self.assertTrue("[DEBUG] Uitdaging: meerdere matches huisnr 7 in 7e Doelpakstraat 7" in out.getvalue())
        self.assertTrue("[ERROR] Kan huisnummer 0 niet vinden in adres 'Doelpakstraat'" in out.getvalue())

        # keys check
        data = [
            {
                'club_number': '1',
            },
        ]
        out = OutputBuffer()
        v = ImportHistCrmVerenigingen(out, True)
        v.importeer(data)
        # print('\nout: %s' % out.getvalue())
        self.assertTrue("[ERROR] Verplichte sleutel 'name' niet aanwezig in de 'club{vereniging}' data")

        # trigger de crash optie
        data = [
            {
                'club_number': 'crash',
                'prefix': '',
                'name': '',
                'address': '',
                'postal_code': '',
                'location_name': '',
                'iso_abbr': '',
                'latitude': '',
                'longitude': '',
                'coc_number': None,
                'member_from': '1990-01-01',
                'member_until': '9999-12-31',
            },
        ]
        out = OutputBuffer()
        v = ImportHistCrmVerenigingen(out, True)

        with self.assertRaises(Exception) as exc:
            v.importeer(data)
        # print('exc.msg=%s' % repr(exc.exception))
        self.assertEqual(exc.exception.args[0], 'crash test')

# end of file
