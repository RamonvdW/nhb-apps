# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from DataApi.import_base import ImportCrmBase
from DataApi.models import DataApiLidmaatschap
from datetime import datetime, date, timedelta


EXPECTED_MEMBER_KEYS = ('member_number', 'birthday', 'gender',
                        'postal_code', 'iso_abbr', 'date_of_death',
                        'club_number', 'member_club_from', 'member_club_until',
                        'club_prev_number', 'member_club_prev_from', 'member_club_prev_until')
OPTIONAL_MEMBER_KEYS = ('skill_levels', 'educations', 'latitude', 'longitude', 'location_name',
                        'phone_business', 'phone_mobile', 'phone_private', 'para_code', 'address',
                        'initials', 'name', 'prefix', 'first_name', 'birthplace', 'email', 'wa_id',
                        'member_from', 'member_until', 'blocked',
                        'member_from_club', 'member_until_club')        # obsolete


class ImportHistCrmLidmaatschappen(ImportCrmBase):

    def __init__(self, *args):
        super().__init__(*args)

        self.count_actief = 0
        self.count_gestopt = 0
        self.count_ver_null = 0

        self._cache_lms = dict()    # [lid_nr] = [DataApiLidmaatschap, ...]
        self._vul_cache()
        self._changed_and_new_lms_pks = list()
        self.date_now = datetime.now().date()
        self.date_now_str = self.date_now.strftime('%Y-%m-%d')

        self.oudste_datum_in = self.date_now - timedelta(days=settings.DDI_LMS_KEEP_HISTORY_DAYS)

    def _vul_cache(self):
        for lms in DataApiLidmaatschap.objects.order_by('pk'):      # oudste eerst
            try:
                self._cache_lms[lms.lid_nr].append(lms)
            except KeyError:
                self._cache_lms[lms.lid_nr] = [lms]

            if lms.afmeld_datum != '':
                self.count_gestopt += 1
            elif lms.ver_nr == 0:
                self.count_ver_null += 1
            else:
                self.count_actief += 1
        # for

    def _zoek_actief_lms(self, lid_nr: int) -> DataApiLidmaatschap | None:
        lms_lijst = self._cache_lms.get(lid_nr, [])
        for lms in lms_lijst:
            if lms.afmeld_datum == '':
                return lms
        # for
        return None

    def _vind_lidmaatschap(self, lid_nr: int, aanmeld_datum: str) -> DataApiLidmaatschap | None:
        lms_lijst = self._cache_lms.get(lid_nr, [])
        if len(lms_lijst) == 0:
            # helemaal niets gevonden voor dit lid
            return None

        # fallback = meest recente
        laatste_lms = lms_lijst[-1]

        # probeer een exacte match te vinden op de aanmelddatum
        for lms in lms_lijst:
            if lms.afmeld_datum == '' and lms.aanmeld_datum == aanmeld_datum:
                laatste_lms = lms
        # for

        return laatste_lms

    def _maak_lms(self,
                  lid_nr: int, ver_nr: int, geslacht: str,
                  geboorte_datum: str, aanmeld_datum: str,
                  land_iso: str, postcode: str):

        lms = DataApiLidmaatschap(
                    lid_nr=lid_nr,
                    ver_nr=ver_nr,
                    aanmeld_datum=aanmeld_datum,
                    geboorte_datum=geboorte_datum,
                    geslacht=geslacht,
                    land_iso=land_iso,
                    postcode=postcode)
        if not self.dryrun:
            lms.save()

        self.count_toevoegingen += 1
        self.count_actief += 1

        try:
            self._cache_lms[lid_nr].append(lms)
        except KeyError:
            self._cache_lms[lid_nr] = [lms]

        return lms

    def _afmelden(self, lms: DataApiLidmaatschap, afmeld_datum: str):
        # let op: ver_nr behouden
        lms.afmeld_datum = afmeld_datum
        self.out_info('Einde lms: %s' % lms)

        if not self.dryrun:
            lms.save(update_fields=['afmeld_datum'])
            self._changed_and_new_lms_pks.append(lms.pk)

        self.count_afmeldingen += 1
        if lms.ver_nr > 0:
            self.count_actief -= 1
        self.count_gestopt += 1

    def _store_einde_lms(self, lid_nr: int,
                         prev_ver_nr: int, prev_from: date, prev_until: date,
                         geslacht: str, geboorte_datum: date,
                         land_iso: str, postcode: str,
                         used_lms: DataApiLidmaatschap | None):

        aanmeld_datum = prev_from.strftime('%Y-%m-%d')
        afmeld_datum = prev_until.strftime('%Y-%m-%d')
        geboorte_datum = geboorte_datum.strftime('%Y-%m-%d')

        lms_lijst = self._cache_lms.get(lid_nr, [])
        lms_gekozen = list()
        for lms in lms_lijst:
            if lms == used_lms:
                continue

            if lms.ver_nr == prev_ver_nr:
                if lms.aanmeld_datum == aanmeld_datum:
                    if lms.afmeld_datum == afmeld_datum:
                        return lms     # exact match

                    # begin lms klopt
                    if lms.afmeld_datum == '':
                        self._afmelden(lms, afmeld_datum)
                        return lms

                    # wijzig de afmeld_datum
                    self.out_info('Correctie afmelddatum: %s naar %s' % (lms, afmeld_datum))
                    lms.afmeld_datum = afmeld_datum
                    if not self.dryrun:
                        lms.save()
                    self._changed_and_new_lms_pks.append(lms.pk)
                    return lms

                lms_gekozen.append(lms)
        # for

        # maximaal 2 jaar aan data opslaan
        if prev_until < self.oudste_datum_in:
            return None

        if len(lms_gekozen) == 1:
            lms = lms_gekozen[0]
            do_save = False

            if lms.aanmeld_datum != aanmeld_datum:
                self.out_info('Correctie aanmelddatum: %s naar %s' % (lms, aanmeld_datum))
                lms.aanmeld_datum = aanmeld_datum
                do_save = True

            if lms.afmeld_datum != afmeld_datum:
                self.out_info('Correctie afmelddatum: %s naar %s' % (lms, afmeld_datum))
                lms.afmeld_datum = afmeld_datum
                do_save = True

            if do_save and not self.dryrun:
                lms.save()
            self._changed_and_new_lms_pks.append(lms.pk)
            return lms

        if len(lms_gekozen) == 0:
            # maak nieuw record aan
            lms = self._maak_lms(lid_nr, prev_ver_nr, geslacht, geboorte_datum, aanmeld_datum, land_iso, postcode)
            self._afmelden(lms, afmeld_datum)
            return lms

        for lms in lms_gekozen:
            if lms.afmeld_datum != '':
                if aanmeld_datum >= lms.aanmeld_datum and afmeld_datum <= lms.afmeld_datum:
                    # verkleining van deze datum reeks
                    self.out_info('Verklein datums: %s naar %s .. %s' % (lms, aanmeld_datum, afmeld_datum))
                    lms.aanmeld_datum = aanmeld_datum
                    lms.afmeld_datum = afmeld_datum
                    self.count_wijzigingen += 1
                    if not self.dryrun:
                        lms.save()
                    return lms
        # for

        self.out_error('{store_einde_lms} lid %s, ver %s [%s .. %s]\n      Kiezen uit: %s' % (
                            lid_nr, prev_ver_nr, aanmeld_datum, afmeld_datum, repr(lms_gekozen)))
        return None

    def _store_wijzigingen(self, lms: DataApiLidmaatschap, geboorte_datum: str, geslacht: str, postcode: str, land_iso: str):
        # wijzigingen doorvoeren
        updated = list()

        if lms.geboorte_datum != geboorte_datum:
            self.out_warning('Geboortedatum aangepast naar %s (was %s)' % (geboorte_datum, lms))
            lms.geboorte_datum = geboorte_datum
            updated.append('geboorte_datum')

        if lms.geslacht != geslacht:
            self.out_info('Geslacht aangepast naar %s (was %s)' % (geslacht, lms))
            lms.geslacht = geslacht
            updated.append('geslacht')

        if lms.postcode != postcode:
            if len(lms.postcode) == 6 and lms.land_iso == 'NL' and len(postcode) < 6 and lms.postcode[:2] == postcode[:2]:
                self.out_info('Postcode aanpassing van %s naar %s voorkomen voor %s' % (lms.postcode, postcode, lms))
            elif len(lms.postcode) == 6 and lms.land_iso == 'NL' and postcode == '':
                self.out_info('Postcode aanpassing van %s naar %s voorkomen voor %s' % (lms.postcode, repr(postcode), lms))
            else:
                self.out_info('Postcode aangepast: %s naar %s' % (lms, postcode))
                lms.postcode = postcode
                updated.append('postcode')

                # retroactief aanpassen in andere lms van dit lid
                lms_lijst = self._cache_lms[lms.lid_nr]
                for lms2 in lms_lijst:
                    # zelfde postcode, andere land code?
                    if lms2.postcode != postcode: # and postcode.startswith(lms2.postcode):
                        self.out_info('Postcode retroactief aangepast: %s naar %s' % (lms2, postcode))
                        lms2.postcode = postcode
                        #lms2.save(update_fields=['postcode'])
                # for

        if lms.land_iso != land_iso:
            self.out_info('Land code aangepast naar %s (was %s)' % (land_iso, lms))
            lms.land_iso = land_iso
            updated.append('land_iso')

            # retroactief aanpassen in andere lms van dit lid
            lms_lijst = self._cache_lms[lms.lid_nr]
            for lms2 in lms_lijst:
                # zelfde postcode, andere land code?
                if lms2.postcode == lms.postcode and lms2.land_iso != land_iso:
                    self.out_info('Land code retroactief aangepast naar %s (was %s)' % (land_iso, lms2))
                    lms2.land_iso = land_iso
                    lms2.save(update_fields=['land_iso'])
            # for

        if len(updated) > 0:
            self.count_wijzigingen += len(updated)
            if not self.dryrun:
                lms.save(update_fields=updated)

    def _store_actief_lms(self,
                   lid_nr: int, ver_nr: int,
                   geslacht: str, geboorte_datum: date,
                   land_iso: str, postcode: str,
                   lid_sinds: date):

        """ sla het actieve lidmaatschap op
            garantie: ver_nr > 0
        """

        geboorte_datum = geboorte_datum.strftime('%Y-%m-%d')
        aanmeld_datum = lid_sinds.strftime('%Y-%m-%d')          # dit is de historische aanmelddatum

        lms = self._zoek_actief_lms(lid_nr)
        if lms is None:
            # nieuw lid
            lms = self._maak_lms(lid_nr, ver_nr, geslacht, geboorte_datum, aanmeld_datum, land_iso, postcode)
            self.out_info('Nieuw lms: %s' % lms)
            return

        self._store_wijzigingen(lms, geboorte_datum, geslacht, postcode, land_iso)

    def _parse_datum(self, lid_nr: int, veld_naam: str, datum_str: str|None) -> date|None:
        if datum_str is None:
            return None

        if datum_str.startswith('9999-'):
            return None

        try:
            datum = datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
        except (ValueError, TypeError):
            self.out_error('Lid %s heeft geen valide %s: %s' % (lid_nr, veld_naam, repr(datum_str)))
            datum = None

        return datum

    def _parse_member_from_until(self, lid_nr: int, member: dict,
                                 veld_from: str, veld_until: str) -> tuple[date|None, date|None]:
        datum_from = self._parse_datum(lid_nr, veld_from, member.get(veld_from, ''))
        datum_until = self._parse_datum(lid_nr, veld_until, member.get(veld_until, ''))
        return datum_from, datum_until

    def _importeer_data(self, data: list):
        """ Importeert data van alle leden """

        # check alleen het eerste record
        if self.check_keys(data[0].keys(), EXPECTED_MEMBER_KEYS, OPTIONAL_MEMBER_KEYS, "member{sporters}"):
            return

        # houd bij welke leden lid_nrs in de database zitten
        # als deze niet meer voorkomen, dan zijn ze verwijderd
        lid_nrs = list(self._cache_lms.keys())

        """ JSON velden (string, except):
             'member_number':          int,
             'club_number':            int,
             'club_prev_number':       int,
             'birthday':               string YYYY-MM-DD
             'gender':                 'M' of 'V'/'F' of 'X'
             'member_club_from':       string YYYY-MM-DD  (huidige of toekomstige club)
             'member_club_until':      string YYYY-MM-DD  (afgelopen lidmaatschap of 9999-12-31)
             'member_club_prev_from':  string YYYY-MM-DD  (huidige of toekomstige club)
             'member_club_prev_until': string YYYY-MM-DD  (afgelopen lidmaatschap of 9999-12-31)
             'date_of_death':          string YYYY-MM-DD or null
             'postal_code',
             'iso_abbr': 'NL',         land code
        """
        for member in data:

            member_from = member.get('member_from', '9999-12-31')
            if member_from and member_from > self.date_now_str:
                # toekomstige leden overslaan
                continue

            lid_nr = member['member_number']
            if lid_nr in settings.CRM_IMPORT_SKIP_MEMBERS:
                # silently skip some numbers
                continue
            try:
                lid_nr = int(lid_nr)
            except ValueError:
                self.out_error('Foutief bondsnummer: %s (geen getal)' % lid_nr)
                continue

            lid_ver_nr = 0
            ver_nr = member['club_number']
            if ver_nr:
                try:
                    lid_ver_nr = int(ver_nr)
                except ValueError:
                    pass

            lid_prev_ver_nr = 0
            ver_nr = member['club_prev_number']
            if ver_nr:
                try:
                    lid_prev_ver_nr = int(ver_nr)
                except ValueError:
                    pass

            if member['birthday'] and member['birthday'][0:0+2] not in ("19", "20"):
                self.out_error('Lid %s heeft geen valide geboortedatum: %s' % (lid_nr, repr(member['birthday'])))
                continue
            try:
                lid_geboorte_datum = datetime.strptime(member['birthday'], "%Y-%m-%d").date()   # YYYY-MM-DD
            except (ValueError, TypeError):
                self.out_error('Lid %s heeft geen valide geboortedatum: %s' % (lid_nr, repr(member['birthday'])))
                continue

            lid_geslacht = member['gender']
            if lid_geslacht not in ('M', 'F', 'V', 'X'):
                self.out_error('Lid %s heeft onbekend geslacht: %s' % (lid_nr, lid_geslacht))
                continue
            if lid_geslacht == 'F':
                lid_geslacht = 'V'

            land_iso = member['iso_abbr']
            if not land_iso:
                land_iso = 'NL'

            # postcode + huisnummer maken
            lid_postcode = ''
            postcode = member['postal_code']
            if postcode:
                lid_postcode = postcode.upper()     # sommige postcodes zijn kleine letters
                if land_iso == 'NL':
                    lid_postcode = lid_postcode.replace(' ', '')
                    if len(lid_postcode) != 6:
                        plaats = member.get('location_name', '?')   # optioneel veld
                        self.out_warning('Lid %s uit plaats %s, land %s heeft postcode %s' % (
                                    lid_nr, plaats, land_iso, repr(lid_postcode)))

            # lidmaatschap
            from_until_1 = self._parse_member_from_until(lid_nr, member,
                                                         'member_club_from', 'member_club_until')
            from_until_2 = self._parse_member_from_until(lid_nr, member,
                                                         'member_club_prev_from', 'member_club_prev_until')

            # datum overlijden
            overleden_datum = member.get('date_of_death', None)
            if overleden_datum:
                try:
                    d_o = datetime.strptime(member['date_of_death'], "%Y-%m-%d").date()
                except (ValueError, TypeError):
                    self.out_error('Lid %s heeft geen valide datum van overlijden: %s' %
                                        (lid_nr, repr(member['date_of_death'])))
                    continue

                if from_until_1[-1] is None:
                    self.out_error('Lid %s heeft datum overlijden=%s maar is nog lid' % (lid_nr, d_o))

            if lid_prev_ver_nr == 0 and lid_ver_nr == 0:
                self.out_warning('Lid %s heeft geen actieve of prev vereniging' % lid_nr)

            used_lms = None
            if lid_prev_ver_nr != 0:
                datum_from, datum_until = from_until_2
                if datum_from and datum_until:
                    used_lms = self._store_einde_lms(lid_nr,
                                                     lid_prev_ver_nr, datum_from, datum_until,
                                                     lid_geslacht, lid_geboorte_datum, land_iso, lid_postcode,
                                                     used_lms)
                else:
                    self.out_error('Lid %s prev ver %s: ontbreekt prev datum %s, %s' % (lid_nr, lid_prev_ver_nr,
                                                                                        datum_from, datum_until))

            if lid_ver_nr != 0:
                datum_from, datum_until = from_until_1
                if not datum_from:
                    self.out_error('Lid %s bij ver %s heeft member_club_from = %s' % (lid_nr, lid_ver_nr, datum_from))
                else:
                    if datum_until and datum_until <= self.date_now:
                        # afgemeld lid
                        self._store_einde_lms(lid_nr,
                                              lid_ver_nr, datum_from, datum_until,
                                              lid_geslacht, lid_geboorte_datum, land_iso, lid_postcode,
                                              used_lms)
                    else:
                        # actief lid (of afmelddatum in de toekomst)
                        self._store_actief_lms(lid_nr, lid_ver_nr,
                                               lid_geslacht, lid_geboorte_datum,
                                               land_iso, lid_postcode,
                                               datum_from)

            if lid_nr in lid_nrs:
                lid_nrs.remove(lid_nr)
        # for member

        self._lidmaatschappen_stoppen(lid_nrs)

    def _lidmaatschappen_stoppen(self, lid_nrs: list):
        while len(lid_nrs) > 0:
            lid_nr = lid_nrs.pop(0)

            for lms in self._cache_lms.get(lid_nr, []):
                if lms.afmeld_datum == '':
                    self._afmelden(lms, self.date_now_str)
            # for
        # while

    def importeer(self, data: list):
        """ Importeert data van alle leden """
        self._importeer_data(data)

# end of file
