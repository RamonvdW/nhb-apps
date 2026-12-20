# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.utils import timezone
from django.db.models import ProtectedError
from Account.models import AccountSessions
from ImportCRM.import_base import ImportCrmBase
from Records.models import IndivRecord
from Sporter.models import Sporter
from .member_parser import MemberParser, SoortLid, get_vereniging_str
from .import_verenigingen import ImportCrmVerenigingen
import datetime

EXPECTED_MEMBER_KEYS = ('member_number',
                        'blocked',
                        'club_number', 'member_club_from', 'member_club_until',
                        'name', 'prefix', 'first_name', 'initials',
                        'birthday', 'birthplace', 'date_of_death',
                        'gender', 'para_code', 'email', 'wa_id',
                        'address', 'postal_code', 'location_name', 'iso_abbr',
                        'phone_business', 'phone_mobile', 'phone_private',
                        'latitude', 'longitude', 'member_from')
OPTIONAL_MEMBER_KEYS = ('skill_levels',                     # voor import_spelden
                        'educations',                       # voor import opleidingen
                        'member_until',                     # obsolete
                        'club_prev_number', 'member_club_prev_from', 'member_club_prev_until')  # voor DataApi


def dump_sporter(stdout, sporter: Sporter):
    stdout.write('sporter:')
    stdout.write('   .lid_nr = %s' % repr(sporter.lid_nr))
    stdout.write('   .wa_id = %s' % repr(sporter.wa_id))
    stdout.write('   .voornaam = %s' % repr(sporter.voornaam))
    stdout.write('   .achternaam = %s' % repr(sporter.achternaam))
    stdout.write('   .unaccented_naam = %s' % repr(sporter.unaccented_naam))
    stdout.write('   .email = %s' % repr(sporter.email))
    stdout.write('   .telefoon = %s' % repr(sporter.telefoon))
    stdout.write('   .geboorte_datum = %s' % sporter.geboorte_datum)
    stdout.write('   .geboorteplaats = %s' % repr(sporter.geboorteplaats))
    stdout.write('   .geslacht = %s' % sporter.geslacht)
    stdout.write('   .para_classificatie = %s' % repr(sporter.para_classificatie))
    stdout.write('   .sinds_datum = %s' % sporter.sinds_datum)
    stdout.write('   .is_actief_lid = %s' % sporter.is_actief_lid)
    stdout.write('   .bij_vereniging = %s' % sporter.bij_vereniging)
    stdout.write('   .lid_tot_einde_jaar = %s' % sporter.lid_tot_einde_jaar)
    stdout.write('   .account = %s' % sporter.account)
    stdout.write('   .postadres_1 = %s' % repr(sporter.postadres_1))
    stdout.write('   .postadres_2 = %s' % repr(sporter.postadres_2))
    stdout.write('   .postadres_3 = %s' % repr(sporter.postadres_3))
    stdout.write('   .adres_code = %s' % repr(sporter.adres_code))
    stdout.write('   .is_overleden = %s' % sporter.is_overleden)
    stdout.write('   .is_erelid = %s' % sporter.is_erelid)
    stdout.write('   .is_gast = %s' % sporter.is_gast)
    stdout.write('   .scheids = %s' % sporter.scheids)


class ImportCrmSporters(ImportCrmBase):

    def __init__(self, *args, import_date: datetime.date=timezone.now().date(), verbose: bool=False, **kwargs):
        super().__init__(*args, **kwargs)

        self.verbose = verbose
        self._import_verenigingen: ImportCrmVerenigingen | None = None      # wordt gezet in zet_ref()

        self.count_blocked = 0
        self.count_actief = 0
        self.count_afgemeld = 0
        self.count_langer_afgemeld = 0
        self.count_recordhouders = 0
        self.count_lid_no_email = 0

        self.date_now = import_date

        self.lidmaatschap_jaar = 0
        self.zet_lidmaatschap_jaar(self.date_now)

        self._cache_sporter = dict()    # [lid_nr] = Sporter()
        self._alle_lid_nrs = list()
        self._nooit_verwijderen_lid_nrs = list()
        self._vul_cache()

    def zet_refs(self, import_verenigingen: ImportCrmVerenigingen):
        self._import_verenigingen = import_verenigingen

    def zet_lidmaatschap_jaar(self, now: datetime.date):
        self.lidmaatschap_jaar = now.year               # voorbeeld: 2021
        if now.month == 1 and now.day <= 15:
            # tot en met 15 januari hoort bij het voorgaande jaar
            # leden kunnen dus nog uitgeschreven worden tot 15 jan
            self.lidmaatschap_jaar -= 1                 # voorbeeld: 2020

    def _vul_cache(self):
        for sporter in Sporter.objects.select_related('bij_vereniging').all():
            self._cache_sporter[sporter.lid_nr] = sporter
        # for

        # sporters met een NL record op hun naam mogen niet verwijderd worden

        self._nooit_verwijderen_lid_nrs = list(IndivRecord
                                               .objects
                                               .distinct('sporter')
                                               .values_list('sporter__lid_nr', flat=True))
        # self.out_debug('Aantal nooit verwijderen (recordhouders): %s' % len(self._nooit_verwijderen_lid_nrs))
        # self.out_debug('Eerste 5 recordhouders: %s' % repr(self._nooit_verwijderen_lid_nrs[:5]))

    def vind_sporter(self, lid_nr: int | str) -> Sporter | None:
        return self._cache_sporter.get(lid_nr, None)

    def _verwijder_sporters(self, lid_nrs: list):
        # self.stdout.write('[DEBUG] Volgende %s bondsnummers moeten verwijderd worden: %s' % (len(lid_nrs),
        #                                                                                      repr(lid_nrs)))
        while len(lid_nrs) > 0:
            lid_nr = lid_nrs.pop(0)
            obj = self.vind_sporter(lid_nr)

            if not obj:     # pragma: no cover
                continue

            # behoud fictieve leden en gast accounts (lid van vereniging 8000)
            if obj.bij_vereniging and obj.bij_vereniging.ver_nr in settings.CRM_IMPORT_BEHOUD_CLUB:
                continue

            if obj.is_actief_lid:
                self.out_info('Lid %s: is_actief_lid: ja --> nee' % repr(lid_nr))
                obj.is_actief_lid = False

                if obj.bij_vereniging:
                    self.out_info("            vereniging %s --> geen" % get_vereniging_str(obj.bij_vereniging))
                    obj.bij_vereniging = None

                self.count_wijzigingen += 2
                if not self.dryrun:
                    obj.save()
                    self._cache_sporter[obj.pk] = obj
                # FUTURE: afhandelen van het inactiveren/verwijderen van een lid actief is in de bondscompetitie (vooral indien lid van een team)

            elif obj.lid_nr in self._nooit_verwijderen_lid_nrs:
                # lid heeft een record op zijn naam --> behoud het hele record
                # de CRM applicatie heeft hier nog geen veld voor
                # self.out_info('Lid %s is recordhouder en wordt daarom niet verwijderd' % obj.lid_nr)
                self.count_recordhouders += 1

            else:
                # lid echt verwijderen
                #
                # echt verwijderen van een lid is een groot risico gezien aangezien het verwijderen
                # van gerelateerde records tot niet herstelbare schade kan lijden.
                #
                # de database structuur is beveiligd tegen het verwijderen van records die nog in gebruik zijn
                # daarnaast hebben we ook altijd nog de backups.
                # daarom is het en acceptabel risico om deze leden echt te verwijderen.

                self.out_info('Lid %s wordt nu verwijderd' % str(obj))
                if not self.dryrun:
                    if obj.account:
                        # blokkeer inlog
                        account = obj.account
                        account.is_active = False
                        account.save(update_fields=['is_active'])       # noqa

                        # verwijder sessies zodat het account niet meer ingelogd is
                        AccountSessions.objects.filter(account=account).delete()

                        # probeer het account te verwijderen
                        # note: dit resulteert in heel veel queries, om verwijzingen af te handelen (cascade, etc.)
                        try:
                            obj.account.delete()
                        except ProtectedError as exc:
                            # dit kan gebeuren als er nog referenties aan het account zijn
                            # bijvoorbeeld vanuit een bestelling
                            self.out_error('Onverwachte fout bij het verwijderen van het Account %s: %s' % (
                                                repr(obj.account.username), str(exc)))

                    try:
                        del self._cache_sporter[obj.pk]
                        obj.delete()
                        self.count_verwijderingen += 1
                    except ProtectedError as exc:
                        self.out_error('Onverwachte fout bij het verwijderen van Sporter %s: %s' % (
                                            obj.lid_nr, str(exc)))
        # while

    def importeer(self, data: list):
        """ Importeert data van alle leden """

        # check alleen het eerste record
        if self.check_keys(data[0].keys(), EXPECTED_MEMBER_KEYS, OPTIONAL_MEMBER_KEYS, "member{sporters}"):
            return

        assert self._import_verenigingen is not None

        # houd bij welke leden lid_nrs in de database zitten
        # als deze niet meer voorkomen, dan zijn ze verwijderd
        self._alle_lid_nrs = list(self._cache_sporter.keys())

        for member in data:
            lid_nr_str = member['member_number']

            # silently skip some numbers
            if lid_nr_str in settings.CRM_IMPORT_SKIP_MEMBERS:
                continue

            try:
                lid_nr = int(lid_nr_str)
            except ValueError:
                self.out_error('Foutief member_number: %s (geen getal)' % repr(lid_nr_str))
                continue

            moet_blokkeren = False
            data_is_valid = True
            moet_opslaan = False
            is_nieuw = False

            sporter = self.vind_sporter(lid_nr)
            if not sporter:
                # begin een nieuwe sporter
                # deze kan niet opgeslagen worden totdat alle velden ingevuld zijn
                sporter = Sporter(lid_nr=lid_nr)
                moet_opslaan = True
                is_nieuw = True

            parser = MemberParser(member, sporter, self.lidmaatschap_jaar, is_nieuw,
                                  self._import_verenigingen,
                                  self.out_error, self.out_warning, self.out_info,
                                  self.verbose)

            # bepaal het soort lid: actief, afgemeld, etc.
            parser.bepaal_soort_lid()

            if self.verbose:
                self.out_debug('lid_nr=%s, soort_lid=%s' % (lid_nr, parser.soort_lid))
            if parser.moet_opslaan:
                moet_opslaan = True

            if parser.soort_lid in (SoortLid.ACTIEF_LID, SoortLid.TOT_EINDE_JAAR):
                # actief lid
                self.count_actief += 1

                # vereniging opzoeken / bijwerken
                parser.verwerk_vereniging()

                # rest van de velden bijwerken
                parser.verwerk()

                self.count_wijzigingen += parser.count_wijzigingen

                data_is_valid &= parser.data_is_valid
                moet_opslaan |= parser.moet_opslaan
                moet_blokkeren |= parser.moet_blokkeren

                if not moet_blokkeren:
                    if not sporter.email:
                        self.count_lid_no_email += 1
            else:
                # KAN_NIET_BEPALEN, GEBLOKKEERD_LID, TOEKOMSTIG_LID, AFGEMELD_LID, LANG_AFGEMELD_LID
                if parser.soort_lid == SoortLid.GEBLOKKEERD_LID:
                    self.count_blocked += 1

                elif parser.soort_lid == SoortLid.AFGEMELD_LID:
                    self.count_afgemeld += 1

                elif parser.soort_lid == SoortLid.LANG_AFGEMELD_LID:
                    self.count_langer_afgemeld += 1
                    if sporter.bij_vereniging:
                        self.out_error('is langer afgemeld maar heeft vereniging %s' % sporter.bij_vereniging)

                if is_nieuw:
                    moet_opslaan = False
                else:
                    moet_blokkeren = True

            if moet_blokkeren:
                # blokkeer de bestaande sporter
                if sporter.is_actief_lid:       # pragma: no branch
                    self.out_info('Lid %s: is_actief_lid ja --> nee (want blocked)' % sporter.lid_nr)
                    sporter.is_actief_lid = False
                    self.count_wijzigingen += 1
                    moet_opslaan = True

                if sporter.bij_vereniging:      # pragma: no branch
                    self.out_info("Lid %s: bij_vereniging %s --> geen" % (sporter.lid_nr,
                                                                          sporter.bij_vereniging.ver_nr))
                    sporter.bij_vereniging = None
                    self.count_wijzigingen += 1
                    moet_opslaan = True


            if self.verbose:
                # self.out_debug('moet_blokkeren=%s' % moet_blokkeren)
                # self.out_debug('moet_opslaan=%s' % moet_opslaan)
                # self.out_debug('data_is_valid=%s' % data_is_valid)
                # self.out_debug('soort_lid=%s' % parser.soort_lid)
                dump_sporter(self.stdout, sporter)

            if moet_opslaan and data_is_valid:
                if not self.dryrun:
                    sporter.save()
                    self._cache_sporter[sporter.pk] = sporter

                if is_nieuw:
                    self.count_toevoegingen += 1

            if lid_nr in self._alle_lid_nrs:
                # deze sporter niet verwijderen
                self._alle_lid_nrs.remove(lid_nr)
        # for

        # verwijder sporters die niet in de import zaten
        self._verwijder_sporters(self._alle_lid_nrs)

    def _is_actief_lid(self, member: dict) -> SoortLid:
        # implementatie is vergelijkbaar met MemberParser.bepaal_soort_lid

        lid_blocked = member['blocked']
        if lid_blocked:
            return SoortLid.GEBLOKKEERD_LID

        datum_str = member['member_club_until']
        if datum_str is None:
            return SoortLid.TOEKOMSTIG_LID

        if datum_str != '9999-12-31':
            try:
                lid_tot = datetime.datetime.strptime(datum_str, "%Y-%m-%d")
            except (ValueError, TypeError):
                return SoortLid.KAN_NIET_BEPALEN

            lid_tot = lid_tot.date()
            if lid_tot > self.date_now:
                # is in de toekomst geen lid meer, dus nu nog lid
                pass
            else:
                # is afgemeld

                # bereken hoe lang al afgemeld
                dagen_geen_lid = (self.date_now - lid_tot).days

                # meer dan 2 jaar geen lid meer?
                if dagen_geen_lid > 2 * 365:
                    return SoortLid.LANG_AFGEMELD_LID

                if lid_tot.year == self.lidmaatschap_jaar:
                    return SoortLid.TOT_EINDE_JAAR

                return SoortLid.AFGEMELD_LID

        # actief lid
        # analyseer vanaf wanneer
        datum_str = member['member_club_from']
        if not datum_str:
            return SoortLid.KAN_NIET_BEPALEN

        try:
            lid_sinds = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
        except (ValueError, TypeError):
            return SoortLid.KAN_NIET_BEPALEN

        if lid_sinds > self.date_now:
            return SoortLid.TOEKOMSTIG_LID

        return SoortLid.ACTIEF_LID

    def bepaal_benodigde_verenigingen(self, data: list) -> list:
        # retourneer een lijst van verenigingen die aangemaakt moeten worden, zelfs als deze afgemeld is,
        # omdat er referenties zijn vanuit actieve leden
        alle_ver_nrs = set()
        for member in data:
            if self._is_actief_lid(member) in (SoortLid.ACTIEF_LID, SoortLid.TOT_EINDE_JAAR):
                ver_nr = member['club_number']
                alle_ver_nrs.add(int(ver_nr))
        # for
        return list(alle_ver_nrs)


# end of file
