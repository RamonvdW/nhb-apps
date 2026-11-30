# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from DataApi.import_base import ImportCrmBase
from DataApi.models import DataApiLidmaatschap
from datetime import datetime, date, timedelta


EXPECTED_MEMBER_KEYS = ('club_number', 'club_prev_number', 'member_number', 'birthday', 'gender',
                        'postal_code', 'iso_abbr', 'date_of_death', 'member_club_from', 'member_club_until',
                        'member_club_prev_from', 'member_club_prev_until')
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

        self._cache_actieve_lidmaatschappen = dict()    # [lid_nr] = [DataApiLidmaatschap, ...]
        self._vul_cache()
        self._changed_and_new_lms_pks = list()
        self.date_now = datetime.now().date()

        self.oudste_datum_in = self.date_now - timedelta(days=settings.DDI_LMS_KEEP_HISTORY_DAYS)

    def _vul_cache(self):
        for lms in DataApiLidmaatschap.objects.order_by('pk'):      # oudste eerst
            try:
                self._cache_actieve_lidmaatschappen[lms.lid_nr].append(lms)
            except KeyError:
                self._cache_actieve_lidmaatschappen[lms.lid_nr] = [lms]

            if lms.afmeld_datum != '':
                self.count_gestopt += 1
            elif lms.ver_nr == 0:               # pragma: no cover
                self.count_ver_null += 1
            else:
                self.count_actief += 1
        # for

    def _vind_lidmaatschap(self, lid_nr: int, aanmeld_datum: str) -> DataApiLidmaatschap | None:
        lms_lijst = self._cache_actieve_lidmaatschappen.get(lid_nr, [])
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

    def _afmelden(self, lms: DataApiLidmaatschap, afmeld_datum: str):
        # let op: ver_nr behouden
        lms.afmeld_datum = afmeld_datum
        self.out_info('Einde lms: %s' % lms)

        if not self.dryrun:
            lms.save(update_fields=['afmeld_datum'])
            self._changed_and_new_lms_pks.append(lms.pk)

        self.count_afmeldingen += 1
        self.count_actief -= 1
        self.count_gestopt += 1

    def _store_einde_lms(self, lid_nr: int, prev_ver_nr: int, prev_from: date|None, prev_until: date|None):
        if not prev_from or not prev_until or prev_ver_nr == 0:
            return

        aanmeld_datum = prev_from.strftime('%Y-%m-%d')
        afmeld_datum = prev_until.strftime('%Y-%m-%d')

        lms_lijst = self._cache_actieve_lidmaatschappen.get(lid_nr, [])
        lms_gekozen = list()
        for lms in lms_lijst:
            if lms.ver_nr == prev_ver_nr:
                if lms.aanmeld_datum == aanmeld_datum:
                    if lms.afmeld_datum == afmeld_datum:
                        return      # exact match

                    # begin lms klopt --> zet einde lms
                    if lms.afmeld_datum == '':
                        self._afmelden(lms, afmeld_datum)
                        return

                    # wijzig de afmeld_datum
                    self.out_info('Correctie afmelddatum: %s naar %s' % (lms, afmeld_datum))
                    lms.afmeld_datum = afmeld_datum
                    if not self.dryrun:
                        lms.save()
                    self._changed_and_new_lms_pks.append(lms.pk)
                    return

                lms_gekozen.append(lms)
        # for

        return  # TODO: implementatie afronden
        print('{store_einde_lms} lid %s, ver %s [%s .. %s]' % (lid_nr, prev_ver_nr, aanmeld_datum, afmeld_datum))
        print('  lms_gekozen: %s' % repr(lms_gekozen))

        # maximaal 2 jaar aan data opslaan
        if prev_until < self.oudste_datum_in:
            return

        if len(lms_gekozen) == 1:
            # wijzig de aanmeld_datum en afmeld_datum
            lms = lms_gekozen[0]
            lms.aanmeld_datum = aanmeld_datum
            lms.afmeld_datum = afmeld_datum
            if not self.dryrun:
                lms.save()
            self._changed_and_new_lms_pks.append(lms.pk)
            return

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

        try:
            self._cache_actieve_lidmaatschappen[lid_nr].append(lms)
        except KeyError:
            self._cache_actieve_lidmaatschappen[lid_nr] = [lms]

        return lms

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
                self.out_info('Postcode aangepast naar %s (was %s)' % (postcode, lms))
                lms.postcode = postcode
                updated.append('postcode')

                # retroactief aanpassen in andere lms van dit lid
                lms_lijst = self._cache_actieve_lidmaatschappen[lms.lid_nr]
                for lms2 in lms_lijst:
                    # zelfde postcode, andere land code?
                    if lms2.postcode != postcode: # and postcode.startswith(lms2.postcode):
                        self.out_info('Postcode retroactief aanpassen?? naar %s (was %s)' % (postcode, lms2))
                        lms2.postcode = postcode
                        #lms2.save(update_fields=['postcode'])
                # for

        if lms.land_iso != land_iso:
            self.out_info('Land code aangepast naar %s (was %s)' % (land_iso, lms))
            lms.land_iso = land_iso
            updated.append('land_iso')

            # retroactief aanpassen in andere lms van dit lid
            lms_lijst = self._cache_actieve_lidmaatschappen[lms.lid_nr]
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
                   lid_sinds: date, lid_tot: date | None):

        geboorte_datum = geboorte_datum.strftime('%Y-%m-%d')
        aanmeld_datum = lid_sinds.strftime('%Y-%m-%d')          # dit is de historische aanmelddatum
        afmeld_datum = lid_tot.strftime('%Y-%m-%d') if lid_tot else ''
        surrogaat_afmeld_datum = ''
        if not afmeld_datum:
            temp = lid_sinds - timedelta(days=1)
            if temp < self.date_now:
                surrogaat_afmeld_datum = temp.strftime('%Y-%m-%d')

        lms_lijst = self._cache_actieve_lidmaatschappen.get(lid_nr, [])
        if len(lms_lijst) == 0:
            if not ver_nr:
                # al afgemeld, maar geen lms bekend
                if afmeld_datum < "2021-01-01":         # TODO: niet meer nodig; verwijder
                    # erg lang geleden --> niet meer melden
                    return

                if afmeld_datum != '':
                    # vereniging is niet bekend, dus dit kunnen we niet meer opslaan
                    self.out_warning('Onbekend lidmaatschap %s [%s %s %s-%s] van %s tot %s bij vereniging ??' % (lid_nr, geboorte_datum, geslacht, land_iso, postcode, aanmeld_datum, afmeld_datum))
                    return

                self.out_warning('Onbekend lid: %s [%s %s %s-%s] van %s tot %s' % (lid_nr, geboorte_datum, geslacht, land_iso, postcode, aanmeld_datum, afmeld_datum))
                return

            # nieuw lid
            lms = self._maak_lms(lid_nr, ver_nr, geslacht, geboorte_datum, aanmeld_datum, land_iso, postcode)
            self.out_info('Nieuw lms (1): %s' % lms)
            return

        lms = lms_lijst[-1]

        self._store_wijzigingen(lms, geboorte_datum, geslacht, postcode, land_iso)

        if not ver_nr:
            if afmeld_datum != '' and lms.afmeld_datum != '':
                # valt de echte range in de oude range?
                if lms.aanmeld_datum != aanmeld_datum or afmeld_datum != lms.afmeld_datum:
                    if lms.aanmeld_datum <= aanmeld_datum and afmeld_datum <= lms.afmeld_datum:
                        self.out_info('Correctie datums lms %s --> [%s .. %s]' % (lms, aanmeld_datum, afmeld_datum))
                        lms.aanmeld_datum = aanmeld_datum
                        lms.afmeld_datum = afmeld_datum
                        if not self.dryrun:
                            lms.save(update_fields=['aanmeld_datum', 'afmeld_datum'])
                        return

                if aanmeld_datum > lms.afmeld_datum:
                    # assume: terug bij zelfde vereniging
                    lms = self._maak_lms(lid_nr, lms.ver_nr, geslacht, geboorte_datum, aanmeld_datum, land_iso, postcode)
                    self.out_info('Nieuw lms (2): %s' % lms)
                    self._afmelden(lms, afmeld_datum)
                    return

                if lms.aanmeld_datum != aanmeld_datum:
                    self.out_error('Lid %s [%s .. %s] oude lms %s' % (lid_nr, aanmeld_datum, afmeld_datum, lms))

                # al geregistreerd
                return

            # huidige record afsluiten
            if lms.afmeld_datum != '':
                # niets te doen
                return

            if afmeld_datum:
                if afmeld_datum < lms.aanmeld_datum:
                    self.out_error('Lid %s afmeld_datum %s hoort niet bij (1) lms %s' % (lid_nr, afmeld_datum, lms))
                else:
                    self._afmelden(lms, afmeld_datum)
            else:
                self.out_error('Lid %s oude lms moet afgesloten worden, maar er is geen afmelddatum! (1) surrogaat=%s' % (lid_nr, surrogaat_afmeld_datum))

            return

        if lms.ver_nr != ver_nr:
            self.out_info('Overstap lid %s naar ver %s' % (lid_nr, ver_nr))
            # for lms2 in lms_lijst:
            #     self.out_debug(str(lms2))

            if lms.afmeld_datum == '':
                # huidige record afsluiten en nieuwe beginnen
                if not afmeld_datum:
                    afmeld_datum = surrogaat_afmeld_datum

                if not afmeld_datum:
                    self.out_error('Lid %s oude lms moet afgesloten worden, maar er is geen afmelddatum! (2)' % lid_nr)
                elif afmeld_datum < lms.aanmeld_datum:
                    self.out_error('Lid %s afmeld_datum %s hoort niet bij (2) lms %s' % (lid_nr, afmeld_datum, lms))
                else:
                    self._afmelden(lms, afmeld_datum)

                    if aanmeld_datum < lms.afmeld_datum:
                        self.out_error('Aanmelddatum vóór vorige afmelddatum: %s < %s' % (aanmeld_datum, lms.afmeld_datum))
                        return

            lms = self._maak_lms(lid_nr, ver_nr, geslacht, geboorte_datum, aanmeld_datum, land_iso, postcode)
            self.out_info('Nieuw lms (3): %s' % lms)
            return

        # ver_nr matcht

        if afmeld_datum == lms.afmeld_datum:
            # administratie klopt - niets meer aan doen
            return

        if afmeld_datum == '' and lms.afmeld_datum == '':
            # lms is het actieve lidmaatschap bij een vereniging

            # mogelijke correctie van de aanmeld_datum
            if lms.aanmeld_datum == aanmeld_datum:
                return

            self.out_info('Correctie aanmelddatum voor lid %s bij ver %s: %s --> %s' % (lid_nr,
                                                                                        ver_nr,
                                                                                        lms.aanmeld_datum,
                                                                                        aanmeld_datum))
            lms.aanmeld_datum = aanmeld_datum
            if not self.dryrun:
                lms.save(update_fields=['aanmeld_datum'])
            return

        if lms.afmeld_datum != '' and afmeld_datum == '':
            # we hebben een nieuw record nodig
            lms = self._maak_lms(lid_nr, ver_nr, geslacht, geboorte_datum, aanmeld_datum, land_iso, postcode)
            self.out_info('Nieuw lms (4): %s' % lms)
            return

        if lms.afmeld_datum == '' and afmeld_datum != '' and lms.aanmeld_datum == aanmeld_datum:
            # toekomstig einde nog niet verwerken
            if lid_tot < self.date_now:
                # einde van dit lidmaatschap
                lms.afmeld_datum = afmeld_datum
                self.out_info('Afmelding lms %s' % lms)
                if not self.dryrun:
                    lms.save(update_fields=['afmeld_datum'])
            return

        self.out_debug('{store} Onduidelijk: lid_nr=%s ver_nr=%s aanmelddatum=%s afmelddatum=%s' % (lid_nr, ver_nr, aanmeld_datum, afmeld_datum))
        for lms in lms_lijst:
            print('   %s' % lms)
        # for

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
        lid_nrs = list(self._cache_actieve_lidmaatschappen.keys())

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

            from_until_stack = [from_until_1, from_until_2]

            huidige_from = huidige_until = None
            if lid_ver_nr != 0:
                huidige_from, huidige_until = from_until_stack.pop(0)

            if lid_prev_ver_nr != 0:
                prev_from, prev_until = from_until_stack.pop(0)

                # lid_prev_ver_nr is niet betrouwbaar als lid_ver_nr == 0
                if lid_ver_nr != 0:
                    self._store_einde_lms(lid_nr, lid_prev_ver_nr, prev_from, prev_until)

            if lid_ver_nr != 0 and huidige_from:
                self._store_actief_lms(lid_nr, lid_ver_nr,
                                       lid_geslacht, lid_geboorte_datum,
                                       land_iso, lid_postcode,
                                       huidige_from, huidige_until)

            if lid_nr in lid_nrs:
                lid_nrs.remove(lid_nr)
        # for member

        self._lidmaatschappen_stoppen(lid_nrs)

    def _lidmaatschappen_stoppen(self, lid_nrs: list):
        while len(lid_nrs) > 0:
            lid_nr = lid_nrs.pop(0)

            for lms in self._cache_actieve_lidmaatschappen.get(lid_nr, []):
                if lms.afmeld_datum == '':
                    self.out_error('Lid %s moet afgemeld worden (niet meer in CRM data), maar geen afmelddatum' % lid_nr)
                    # self._afmelden(lms, self.afmelddatum)
            # for
        # while

    def importeer(self, data: list):
        """ Importeert data van alle leden """
        self._importeer_data(data)

# end of file
