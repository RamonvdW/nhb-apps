# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from django.utils import timezone
from django.db.models import ProtectedError
from Account.models import AccountSessions
from ImportCRM.import_base import ImportCrmBase
from Mailer.operations import mailer_email_is_valide
from Overig.helpers import maak_unaccented
from Records.models import IndivRecord
from Sporter.models import Sporter
from Vereniging.models import Vereniging
from .import_verenigingen import ImportCrmVerenigingen
import datetime
import enum

EXPECTED_MEMBER_KEYS = ('member_number',
                        'blocked',
                        'club_number', 'member_club_from', 'member_club_until',
                        'name', 'prefix', 'first_name', 'initials',
                        'birthday', 'birthplace', 'date_of_death',
                        'gender', 'para_code', 'email', 'wa_id',
                        'address', 'postal_code', 'location_name', 'iso_abbr',
                        'phone_business', 'phone_mobile', 'phone_private',
                        'latitude', 'longitude')
OPTIONAL_MEMBER_KEYS = ('skill_levels',                     # voor import_spelden
                        'educations',                       # voor import opleidingen
                        'member_from', 'member_until',      # obsolete
                        'club_prev_number', 'member_club_prev_from', 'member_club_prev_until')  # voor DataApi


class SoortLid(enum.Enum):
    KAN_NIET_BEPALEN = 0
    GEBLOKKEERD_LID = 1     # niets meer laten doen in MH
    OVERLEDEN_LID = 2       # zelfde als geblokkeerd
    TOEKOMSTIG_LID = 3      # wordt in de toekomst pas actief
    ACTIEF_LID = 4          # actief nu en in de toekomst
    TOT_EINDE_JAAR = 5      # tot einde van het jaar actief houden
    AFGEMELD_LID = 6        # was tot ergens in het verleden lid
    LANG_AFGEMELD_LID = 7   # verwijderen


def _dump_sporter(sporter: Sporter):
    print('sporter:')
    print('   .lid_nr = %s' % repr(sporter.lid_nr))
    print('   .wa_id = %s' % repr(sporter.wa_id))
    print('   .voornaam = %s' % repr(sporter.voornaam))
    print('   .achternaam = %s' % repr(sporter.achternaam))
    print('   .unaccented_naam = %s' % repr(sporter.unaccented_naam))
    print('   .email = %s' % repr(sporter.email))
    print('   .telefoon = %s' % repr(sporter.telefoon))
    print('   .geboorte_datum = %s' % sporter.geboorte_datum)
    print('   .geboorteplaats = %s' % repr(sporter.geboorteplaats))
    print('   .geslacht = %s' % sporter.geslacht)
    print('   .para_classificatie = %s' % repr(sporter.para_classificatie))
    print('   .sinds_datum = %s' % sporter.sinds_datum)
    print('   .is_actief_lid = %s' % sporter.is_actief_lid)
    print('   .bij_vereniging = %s' % sporter.bij_vereniging)
    print('   .lid_tot_einde_jaar = %s' % sporter.lid_tot_einde_jaar)
    print('   .account = %s' % sporter.account)
    print('   .postadres_1 = %s' % repr(sporter.postadres_1))
    print('   .postadres_2 = %s' % repr(sporter.postadres_2))
    print('   .postadres_3 = %s' % repr(sporter.postadres_3))
    print('   .adres_code = %s' % repr(sporter.adres_code))
    print('   .is_overleden = %s' % sporter.is_overleden)
    print('   .is_erelid = %s' % sporter.is_erelid)
    print('   .is_gast = %s' % sporter.is_gast)
    print('   .scheids = %s' % sporter.scheids)


class MemberParser:

    """ parse + check velden uit een CRM "members" element + Sporter velden bijwerken """

    def __init__(self, member: dict, sporter: Sporter, soort_lid: SoortLid, is_nieuw: bool,
                 error_fnc, warn_fnc, info_fnc):
        self.member: dict = member          # uit de CRM
        self.sporter: Sporter = sporter     # bestaand record of nieuw, leeg en nog niet opgeslagen
        self.soort_lid = soort_lid          # alleen ACTIEF_LID en TOT_EINDE_JAAR
        self.is_nieuw = is_nieuw            # geen delta's rapporteren voor nieuwe leden

        self.count_wijzigingen = 0

        self.data_is_valid = True
        self.moet_opslaan = False

        self.out_error_fnc = error_fnc
        self.out_warning_fnc = warn_fnc
        self.out_info_fnc = info_fnc

    def out_error_lid(self, msg: str):
        msg = 'Lid %s %s' % (self.sporter.lid_nr, msg)
        self.out_error_fnc(msg)

    def out_warning_lid(self, msg: str):
        msg = 'Lid %s %s' % (self.sporter.lid_nr, msg)
        self.out_warning_fnc(msg)

    def out_info_lid(self, msg: str):
        msg = 'Lid %s %s' % (self.sporter.lid_nr, msg)
        self.out_info_fnc(msg)

    @staticmethod
    def _corrigeer_tussenvoegsel(tussenvoegsel: str, _achternaam: str):
        if tussenvoegsel and tussenvoegsel[0].isupper():
            laag = tussenvoegsel.lower()
            if laag in ('de', 'den', 'van', 'van de', 'van der', 'van den', 'ter', 'van t', 'op de', 'ten'):
                tussenvoegsel = laag
            # else:
            #     print(lid_nr, tussenvoegsel, _achternaam)
        return tussenvoegsel

    def _corrigeer_achternaam(self, achternaam):
        """ corrigeer de achternaam van een lid, indien nodig """
        if achternaam.upper().startswith('IJ'):
            if achternaam[:2] != 'IJ':
                # dit kan fout gaan bij niet-NL namen, daarom alleen melden
                new_achternaam = 'IJ' + achternaam[2:]
                self.out_warning_lid("achternaam correctie nodig: %s --> %s" % (repr(achternaam), repr(new_achternaam)))

        return achternaam

    @staticmethod
    def _corrigeer_geboorteplaats(plaats):
        if plaats:
            upper_plaats = plaats.upper()
            if plaats[:2] != upper_plaats[:2] and not "'" in plaats[:2]:
                if upper_plaats[:2] == 'IJ':
                    new_plaats = 'IJ' + plaats[2:]
                else:
                    new_plaats = upper_plaats[0] + plaats[1:]

                # afgesproken dat we dit automatisch aanpassen
                # if plaats != new_plaats:
                #     self.stdout.write("[WARNING] Lid %s: corrigeer geboorteplaats: %s --> %s" % (
                #         lid_nr, repr(plaats), repr(new_plaats)))
                #     self._count_warnings += 1

                return new_plaats

        return plaats

    def _verwerk_naam_en_erelid(self):
        """ CRM velden:
             'name',
             'prefix',              // tussenvoegsel
             'first_name',
             'initials',
        """
        lid_voornaam = self.member['first_name']
        if not lid_voornaam:
            lid_voornaam = self.member['initials']
            if not lid_voornaam:
                self.out_error_lid('heeft geen voornaam of initialen')
                return

        lid_achternaam = self.member['name']
        if not lid_achternaam:
            self.out_error_lid("heeft geen achternaam")
            return

        lid_is_erelid = False
        pos = lid_achternaam.find('(')
        if pos > 0:
            toevoeging = lid_achternaam[pos:]
            new_achternaam = lid_achternaam[:pos].strip()

            if toevoeging in ('(Erelid KHSN)', '(Erevoorzitter KHSN)'):
                lid_is_erelid = True
            else:
                self.out_warning_lid("verwijder toevoeging achternaam: %s --> %s" % (repr(lid_achternaam),
                                                                                     repr(new_achternaam)))

            lid_achternaam = new_achternaam

        lid_achternaam = self._corrigeer_achternaam(lid_achternaam)

        lid_tussenvoegsel = self.member['prefix']
        if lid_tussenvoegsel:
            lid_achternaam = self._corrigeer_tussenvoegsel(lid_tussenvoegsel, lid_achternaam) + ' ' + lid_achternaam

        naam = lid_voornaam + ' ' + lid_achternaam
        lid_unaccented_naam = maak_unaccented(naam)
        if naam.count('(') != naam.count(')'):
            self.out_warning_lid('onbalans in haakjes in %s' % repr(naam))

        for letter in "!@#$%^&*[]{}=_+\\|\":;,<>/?~`":
            if letter in naam:
                self.out_warning_lid("rare tekens in naam %s" % repr(naam))
        # for

        if self.sporter.voornaam != lid_voornaam or self.sporter.achternaam != lid_achternaam:
            self.out_info_lid('naam %s %s --> %s %s' % (self.sporter.voornaam, self.sporter.achternaam,
                                                        lid_voornaam, lid_achternaam))
            self.sporter.voornaam = lid_voornaam
            self.sporter.achternaam = lid_achternaam
            self.count_wijzigingen += 1
            self.moet_opslaan = True

        if lid_unaccented_naam != self.sporter.unaccented_naam:
            self.sporter.unaccented_naam = lid_unaccented_naam
            self.moet_opslaan = True
            # niet nodig om rapporteren, want gekoppeld aan naam

        if self.sporter.is_erelid != lid_is_erelid:
            self.out_info_lid('is_erelid %s --> %s' % (self.sporter.is_erelid, lid_is_erelid))
            self.sporter.is_erelid = lid_is_erelid
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_geboortedatum(self):
        """ CRM velden:
             'birthday':  string YYYY-MM-DD
        """
        datum_str = self.member['birthday']
        try:
            lid_geboren = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
        except (ValueError, TypeError):
            self.data_is_valid = False
            self.out_error_lid('heeft geen valide geboortedatum: %s' % repr(datum_str))
            return

        if self.sporter.geboorte_datum != lid_geboren:
            self.out_info_lid('geboortedatum: %s --> %s' % (self.sporter.geboorte_datum, lid_geboren))
            self.sporter.geboorte_datum = lid_geboren
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_geslacht(self):
        """ CRM velden:
             'gender':  'M' or 'V'/'F'
        """
        lid_geslacht = self.member['gender']

        if lid_geslacht not in ('M', 'F', 'V', 'X'):
            self.out_error_lid('heeft onbekend geslacht: %s (moet zijn: M, F, V of X)' % lid_geslacht)
            lid_geslacht = 'M'  # forceer naar iets valide

        if lid_geslacht == 'F':
            lid_geslacht = 'V'

        if self.sporter.geslacht != lid_geslacht:
            self.out_info_lid('geslacht: %s --> %s' % (self.sporter.geslacht, lid_geslacht))
            self.sporter.geslacht = lid_geslacht
            self.count_wijzigingen += 1
            self.moet_opslaan = True

            voorkeuren = self.sporter.sportervoorkeuren_set.all()
            if len(voorkeuren) > 0:
                voorkeuren = voorkeuren[0]

                if lid_geslacht == 'X':
                    # wijziging naar geslacht X
                    # geef mogelijkheid om een keuze te maken voor de wedstrijden
                    self.out_info_lid('voorkeuren: wedstrijd geslacht instelbaar gemaakt')
                    voorkeuren.wedstrijd_geslacht_gekozen = False
                else:
                    # forceer vaste geslacht voor wedstrijden
                    self.out_info_lid('voorkeuren: wedstrijd geslacht vastgezet')
                    voorkeuren.wedstrijd_geslacht_gekozen = True
                    voorkeuren.wedstrijd_geslacht = lid_geslacht

                voorkeuren.save(update_fields=['wedstrijd_geslacht_gekozen', 'wedstrijd_geslacht'])


    def _verwerk_para_code(self):
        """ CRM velden:
             'para_code':  None of string
        """
        lid_para = self.member['para_code']
        if lid_para is None:
            lid_para = ""  # converts None to string

        if self.sporter.para_classificatie != lid_para:
            self.out_info_lid('para_classificatie: %s --> %s' % (repr(self.sporter.para_classificatie),
                                                                 repr(lid_para)))
            self.sporter.para_classificatie = lid_para
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_email(self):
        """ CRM velden:
             'email':  string
        """
        lid_email = self.member['email']
        if not lid_email:
            lid_email = ""  # converts potential None to string

        if not mailer_email_is_valide(lid_email):  # check alle email adressen
            self.out_error_lid('heeft geen valide e-mail (%s)' % lid_email)
            lid_email = ""  # convert invalid email to no email

        if self.sporter.email != lid_email:
            self.out_info_lid('e-mail: %s --> %s' % (repr(self.sporter.email), repr(lid_email)))
            self.sporter.email = lid_email
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_adres(self):
        """ CRM velden:
             'address':             // 2 regels met newline
             'postal_code',
             'location_name',
             'iso_abbr': 'NL',      // land van location_name, postal_code en address

             'latitude',
             'longitude',
        """

        # postcode + huisnummer maken
        lid_adres_code = ''
        postcode = self.member['postal_code']
        postadres = self.member['address']
        # lat_lon = (member['latitude'], member['longitude'])  --> is van dorp ipv adres?
        if postcode is not None and postadres is not None:
            postcode = postcode.upper()     # sommige postcodes zijn kleine letters

            land_iso = self.member['iso_abbr']
            if land_iso == 'NL':
                no_space_postcode = postcode.replace(' ', '')
                if len(no_space_postcode) != 6:
                    self.out_error_lid('in NL heeft slechte postcode: %s' % repr(no_space_postcode))

            pos = postadres.find(postcode)
            if pos < 0:
                self.out_error_lid(': postcode %s niet gevonden in adres %s' % (repr(postcode), repr(postadres)))
            else:
                # typisch: "Straatnaam 123\n1234 ZZ  Plaats\n"
                sub_postadres = postadres[:pos]             # postcode en verder eraf kappen
                sub_postadres = sub_postadres.strip()       # verwijder newlines
                spl = sub_postadres.split(' ')              # scheid straatnaam en huisnummer
                huis_nr = spl[-1]
                lid_adres_code = postcode.replace(' ', '') + huis_nr

            # try:
            #     check_lat_lon = self._postcode2latlon[postcode]
            # except KeyError:
            #     self._postcode2latlon[postcode] = lat_lon
            # else:
            #     if check_lat_lon != lat_lon:
            #         self.stdout.write('[DEBUG] Multiple lat_lon for postal_code %s: %s, %s' % (
            #                           repr(postcode), repr(check_lat_lon), repr(lat_lon)))

        lid_postadres = list()
        if postadres is not None:
            for regel in postadres.split('\n'):
                regel = regel.strip()
                if regel != '':
                    lid_postadres.append(regel)
        while len(lid_postadres) < 3:
            lid_postadres.append('')
        # while

        if self.sporter.postadres_1 != lid_postadres[0] or self.sporter.postadres_2 != lid_postadres[1] or self.sporter.postadres_3 != lid_postadres[2]:
            self.out_info_lid('postadres_1 %s --> %s' % (repr(self.sporter.postadres_1), repr(lid_postadres[0])))
            self.out_info_lid('postadres_2 %s --> %s' % (repr(self.sporter.postadres_2), repr(lid_postadres[1])))
            if self.sporter.postadres_3 != lid_postadres[2]:  # voorkomt vele '' --> ''
                self.out_info_lid('postadres_3 %s --> %s' % (repr(self.sporter.postadres_3), repr(lid_postadres[2])))
            self.sporter.postadres_1 = lid_postadres[0]
            self.sporter.postadres_2 = lid_postadres[1]
            self.sporter.postadres_3 = lid_postadres[2]
            self.sporter.adres_lat = ''
            self.sporter.adres_lon = ''
            self.count_wijzigingen += 3
            self.moet_opslaan = True

        if self.sporter.adres_code != lid_adres_code:
            if self.sporter.adres_code != '':  # laat toegevoegd veld: voorkom duizenden regels in de log
                self.out_info_lid('adres_code %s --> %s' % (repr(self.sporter.adres_code),
                                                            repr(lid_adres_code)))
            self.sporter.adres_code = lid_adres_code
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_telefoonnummer(self):
        """ CRM velden:
             'phone_business':  None of string "+31123456789"
             'phone_private':   None of string "+31123456789"
             'phone_mobile':    None of string "+31123456789"
        """
        lid_tel_nr = ''
        for field_name in ('phone_mobile', 'phone_private', 'phone_business'):      # hoogste voorkeur eerst
            phone = self.member[field_name]
            if phone is None:
                phone = ''
            phone = phone.strip()
            if phone:
                # geen fouten kunnen vinden in de telefoonnummers, dus geen waarschuwingen nodig
                lid_tel_nr = phone
                break       # gebruik eerste gevonden nummer
        # for

        if self.sporter.telefoon != lid_tel_nr:
            # geen telefoonnummer controle hier
            if self.sporter.telefoon != '':
                self.out_info_lid('telefoonnummer %s --> %s' % (repr(self.sporter.telefoon), repr(lid_tel_nr)))
            self.sporter.telefoon = lid_tel_nr
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_geboorteplaats(self):
        lid_geboorteplaats = self.member['birthplace']
        if not lid_geboorteplaats:
            lid_geboorteplaats = ''     # vervang None to lege string
        else:
            lid_geboorteplaats = self._corrigeer_geboorteplaats(lid_geboorteplaats)

        if self.sporter.geboorteplaats != lid_geboorteplaats:
            self.out_info_lid('geboorteplaats %s --> %s' % (repr(self.sporter.geboorteplaats),
                                                            repr(lid_geboorteplaats)))
            self.sporter.geboorteplaats = lid_geboorteplaats
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_wa_id(self):
        lid_wa_id = self.member['wa_id']
        if not lid_wa_id:
            # verander None in leeg
            lid_wa_id = ''
        else:
            lid_wa_id = str(lid_wa_id)

        if self.sporter.wa_id != lid_wa_id:
            self.out_info_lid('wa_id %s --> %s' % (repr(self.sporter.wa_id), repr(lid_wa_id)))
            self.sporter.wa_id = lid_wa_id
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _importeer_member_velden(self, member: dict, sporter: Sporter, soort_lid: SoortLid, is_nieuw: bool) -> tuple[bool, bool]:
        # importeer de data van een actief lid
        # sporter.lid_nr is al ingevuld, andere velden zijn mogelijk nog leeg
        data_is_valid = True
        moet_opslaan = False

        if sporter.lid_tot_einde_jaar != self.lidmaatschap_jaar:
            if soort_lid == SoortLid.ACTIEF_LID:
                if lid_ver:
                    # lid bij een vereniging, dus het geldt weer een jaar
                    sporter.lid_tot_einde_jaar = self.lidmaatschap_jaar
                    # note: geen telling, geen log regel
                    moet_opslaan = True

        if is_nieuw:
            if not lid_ver:
                self.sporter.lid_tot_einde_jaar -= 1
                self.sporter.is_actief_lid = False

            if lid_blocked:
                self.sporter.is_actief_lid = False


        return data_is_valid, moet_opslaan

    def verwerk(self):
        self._verwerk_naam_en_erelid()
        self._verwerk_telefoonnummer()
        self._verwerk_geboorteplaats()
        self._verwerk_geboortedatum()
        self._verwerk_para_code()
        self._verwerk_adres()
        self._verwerk_wa_id()
        self._verwerk_email()


class ImportCrmSporters(ImportCrmBase):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self._import_verenigingen = None      # wordt gezet in zet_ref()

        self.count_blocked = 0
        self.count_overleden = 0
        self.count_actief = 0
        self.count_afgemeld = 0
        self.count_lang_ex_lid = 0
        self.count_recordhouders = 0
        self.count_lid_no_email = 0

        self.date_now = timezone.now().date()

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
        # self.stdout.write('[DEBUG] Record houders: %s' % repr(self._recordhouder_lid_nrs))

    def vind_sporter(self, lid_nr: int | str) -> Sporter | None:
        try:
            lid_nr = int(lid_nr)
        except ValueError:
            self.out_error('Foutief bondsnummer: %s (geen getal)' % lid_nr)
            return None

        return self._cache_sporter.get(lid_nr, None)


    @staticmethod
    def _get_vereniging_str(ver: Vereniging | None):
        if ver:
            return "%s %s" % (ver.ver_nr, ver.naam)
        return "'geen'"

    def _verwijder_sporters(self, lid_nrs: list):
        # self.stdout.write('[DEBUG] Volgende %s bondsnummers moeten verwijderd worden: %s' % (len(lid_nrs),
        #                                                                                      repr(lid_nrs)))
        while len(lid_nrs) > 0:
            lid_nr = lid_nrs.pop(0)
            obj = self.vind_sporter(lid_nr)

            if obj is None:
                continue

            # behoud fictieve leden en externe leden
            if obj.bij_vereniging and obj.bij_vereniging.ver_nr in settings.CRM_IMPORT_BEHOUD_CLUB:
                continue

            if obj.is_actief_lid:
                self.out_info('Lid %s: is_actief_lid: ja --> nee' % repr(lid_nr))
                self.stdout.write('               vereniging %s --> geen' % self._get_vereniging_str(obj.bij_vereniging))
                obj.is_actief_lid = False
                obj.bij_vereniging = None
                self.count_wijzigingen += 2
                if not self.dryrun:
                    obj.save()
                    self._cache_sporter[obj.pk] = obj
                # FUTURE: afhandelen van het inactiveren/verwijderen van een lid dat in een team zit in een competitie
                # FUTURE: afhandelen van het inactiveren/verwijderen van een lid dat secretaris is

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
                        obj.account.is_active = False
                        obj.account.save(update_fields=['is_active'])

                        # verwijder sessies zodat het account niet meer ingelogd is
                        AccountSessions.objects.filter(account=obj.account).delete()

                        # probeer het account te verwijderen
                        # note: dit resulteert in heel veel queries voor om verwijzingen af te handelen (cascade, etc.)
                        try:
                            obj.account.delete()
                        except ProtectedError as exc:
                            # dit kan gebeuren als er nog referenties aan het account zijn
                            # bijvoorbeeld vanuit een bestelling
                            self.out_error('Onverwachte fout bij het verwijderen van een account: %s' % str(exc))

                    try:
                        del self._cache_sporter[obj.pk]
                        obj.delete()
                        self.count_verwijderingen += 1
                    except ProtectedError as exc:
                        self.out_error('Onverwachte fout bij het verwijderen van een sporter: %s' % str(exc))
        # while

    def _bepaal_soort_lid(self, member: dict, sporter: Sporter) -> tuple[SoortLid, bool]:
        """ JSON velden (string, except):
             'blocked':             bool                    True --> SoortLid.GEBLOKKEERD_LID
             'date_of_death':       null of YYYY-MM-DD      datum --> SoortLid.OVERLEDEN_LID

             // meest recente lidmaatschap:
             'club_number':              int,                   // nooit None
             'member_club_from':         string YYYY-MM-DD      None --> SoortLid.TOEKOMSTIG_LID
                                                                datum in toekomst --> SoortLid.TOEKOMSTIG_LID
             'member_club_until':        string YYYY-MM-DD      // "9999-12-31" --> nog lid
                                                                in de toekomst  --> nog lid
                                                                dit jaar afgemeld  --> SoortLid.TOT_EINDE_JAAR
                                                                >twee jaar geleden --> SoortLid.LANG_AFGEMELD_LID
                                                                anders             --> SoortLid.AFGEMELD_LID

             blocked  date_of_death  member_club_until  member_club_from  SoortLid           is_valid
             -------  -------------  -----------------  ----------------  -----------------  ---------
             True     -              -                 -                  GEBLOKKEERD_LID    True
             False    XXXX           -                 -                  OVERLEDEN_LID      True + warning
             False    YYYY-MM-DD     -                 -                  OVERLEDEN_LID      True
             False    None           None              -                  TOEKOMSTIG_LID     True
             False    None           9999-12-31        None               ACTIEF_LID         True + warning
             False    None           9999-12-31        XXXX               KAN_NIET_BEPALEN   False + error
             False    None           9999-12-31        toekomst           TOEKOMSTIG_LID     True
             False    None           XXXX              -                  KAN_NIET_BEPALEN   False + error
             False    None           <2jr geleden      -                  LANG_AFGEMELD_LID  True
             False    None           verleden          -                  AFGEMELD_LID       True
             False    -


             // lid bij de bond (staat los van de vereniging)
             'member_from':         string YYYY-MM-DD
             'member_until':        string YYYY-MM-DD

             member_from  member_until  notities
             -----------  ------------  -----------
             datum        9999-12-31    sinds datum lid bij de bonds
             datum        einddatum     lid geweest van datum tot einddatum
        """

        moet_opslaan = False

        lid_blocked = member['blocked']
        if lid_blocked:
            self.count_blocked += 1
            return SoortLid.GEBLOKKEERD_LID, moet_opslaan

        # overleden lid (variant van geblokkeerd)
        datum_str = member['date_of_death']
        if datum_str:
            if not sporter.is_overleden:
                try:
                    lid_overleden_datum = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
                except (ValueError, TypeError):
                    self.out_warning('Lid %s heeft geen valide datum van overlijden: %s' % (sporter.lid_nr, repr(datum_str)))
                else:
                    self.out_info('Lid %s is overleden op %s' % (repr(sporter.lid_nr), lid_overleden_datum))
                    sporter.is_overleden = True
                    self.count_wijzigingen += 1
                    moet_opslaan = True

            self.count_overleden += 1
            return SoortLid.OVERLEDEN_LID, moet_opslaan

        datum_str = member['member_club_until']
        if datum_str is None:
            # nog niet lid bij een vereniging
            return SoortLid.TOEKOMSTIG_LID, moet_opslaan

        if datum_str != '9999-12-31':
            # analyseer de einddatum
            try:
                lid_tot = datetime.datetime.strptime(datum_str, "%Y-%m-%d")
            except (ValueError, TypeError):
                self.out_error('Lid %s heeft foutieve member_club_until: %s' % (sporter.lid_nr, repr(datum_str)))
                return SoortLid.KAN_NIET_BEPALEN, moet_opslaan

            lid_tot = lid_tot.date()
            if lid_tot > self.date_now:
                # is in de toekomst geen lid meer, dus nu nog lid
                pass
            else:
                # is afgemeld

                # bereken hoe lang als ex-lid
                dagen_geen_lid = (self.date_now - lid_tot).days

                # meer dan 2 jaar geen lid meer?
                if dagen_geen_lid > 2 * 365:
                    self.count_lang_ex_lid += 1
                    return SoortLid.LANG_AFGEMELD_LID, moet_opslaan

                self.count_afgemeld += 1

                if sporter.lid_tot_einde_jaar == self.lidmaatschap_jaar:
                    return SoortLid.TOT_EINDE_JAAR, moet_opslaan

                return SoortLid.AFGEMELD_LID, moet_opslaan

        # actief lid
        # analyseer vanaf wanneer
        datum_str = member['member_club_from']
        if not datum_str:
            self.out_warning('Lid %s is actief maar heeft geen member_club_from' % sporter.lid_nr)
            return SoortLid.KAN_NIET_BEPALEN, moet_opslaan

        try:
            lid_sinds = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
        except (ValueError, TypeError):
            self.out_error('Lid %s heeft geen valide member_club_from: %s' % (sporter.lid_nr, repr(datum_str)))
            return SoortLid.KAN_NIET_BEPALEN, moet_opslaan

        if lid_sinds > self.date_now:
            self.out_info('Lidmaatschap voor %s gaat pas in op datum: %s' % (sporter.lid_nr, repr(datum_str)))
            return SoortLid.TOEKOMSTIG_LID, moet_opslaan

        if sporter.sinds_datum != lid_sinds:
            self.out_info('Lid %s sinds_datum %s --> %s' % (sporter.lid_nr, repr(sporter.sinds_datum), repr(lid_sinds)))
            sporter.sinds_datum = lid_sinds
            self.count_wijzigingen += 1
            self.moet_opslaan = True

        return SoortLid.ACTIEF_LID, moet_opslaan

    def _verwerk_vereniging(self, member: dict, sporter: Sporter) -> tuple[bool, bool, bool]:
        data_is_valid = True
        moet_opslaan = False
        moet_blokkeren = False

        # bepaal de vereniging
        lid_ver_nr = member['club_number']
        if lid_ver_nr:
            lid_ver = self._import_verenigingen.vind_vereniging(lid_ver_nr)
            if not lid_ver:
                data_is_valid = False
                self.out_error('Kan vereniging %s voor lid %s niet vinden' % (repr(lid_ver_nr), sporter.lid_nr))
        else:
            lid_ver = None

        if sporter.bij_vereniging != lid_ver:
            if sporter.bij_vereniging:
                if lid_ver:
                    self.out_info('Overstap lid %s van vereniging %s naar %s' % (
                                        sporter.lid_nr,
                                        self._get_vereniging_str(sporter.bij_vereniging),
                                        self._get_vereniging_str(lid_ver)))
                    sporter.bij_vereniging = lid_ver
                    self.count_wijzigingen += 1
                    moet_opslaan = True
                else:
                    # als het lid uitgeschreven wordt in het CRM houden we de oude vereniging
                    # vast, tot het einde van het lidmaatschap jaar.
                    # dit voorkomt blokkeren en geen toegang tot de diensten tijdens een overschrijving
                    if sporter.lid_tot_einde_jaar < self.lidmaatschap_jaar:
                        self.out_info('Lid %s: vereniging %s --> "geen"' % (
                                            sporter.lid_nr,
                                            self._get_vereniging_str(sporter.bij_vereniging)))
                        sporter.bij_vereniging = lid_ver
                        self.count_wijzigingen += 1
                        moet_opslaan = True
                        moet_blokkeren = True
            else:
                # sporter begint bij een vereniging
                self.out_info('Lid %s aangemeld bij vereniging %s' % (
                                sporter.lid_nr,
                                self._get_vereniging_str(lid_ver)))
                sporter.bij_vereniging = lid_ver
                self.count_wijzigingen += 1
                moet_opslaan = True

        return data_is_valid, moet_opslaan, moet_blokkeren

    def importeer(self, data: list):
        """ Importeert data van alle leden """

        # check alleen het eerste record
        if self.check_keys(data[0].keys(), EXPECTED_MEMBER_KEYS, OPTIONAL_MEMBER_KEYS, "member{sporters}"):
            return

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

            soort_lid, moet_opslaan2 = self._bepaal_soort_lid(member, sporter)
            if self.verbose:
                self.out_debug('lid_nr=%s, soort_lid=%s' % (lid_nr, soort_lid))
            if moet_opslaan2:
                moet_opslaan = True

            if soort_lid in (SoortLid.ACTIEF_LID, SoortLid.TOT_EINDE_JAAR):
                # actief lid

                # vereniging opzoeken / bijwerken
                data_is_valid, moet_opslaan, moet_blokkeren = self._verwerk_vereniging(member, sporter)

                parser = MemberParser(member, sporter, soort_lid, is_nieuw,
                                      self.out_error, self.out_warning, self.out_info)
                parser.verwerk()
                self.count_wijzigingen += parser.count_wijzigingen

                if not parser.data_is_valid:
                    data_is_valid = False
                if parser.moet_opslaan:
                    moet_opslaan = True

                if not sporter.email:
                    if not moet_blokkeren:
                        self.count_lid_no_email += 1
            else:
                # KAN_NIET_BEPALEN, GEBLOKKEERD_LID, OVERLEDEN_LID, TOEKOMSTIG_LID, AFGEMELD_LID, LANG_AFGEMELD_LID
                if is_nieuw:
                    moet_opslaan = False
                else:
                    moet_blokkeren = True

            if moet_blokkeren:
                # blokkeer de bestaande sporter
                if sporter.is_actief_lid:
                    self.out_info('Lid %s: is_actief_lid ja --> nee (want blocked)' % sporter.lid_nr)
                    sporter.is_actief_lid = False
                    self.count_wijzigingen += 1
                    moet_opslaan = True

                if sporter.bij_vereniging:
                    self.out_info('Lid %s: bij_vereniging %s --> geen' % (sporter.lid_nr,
                                                                          sporter.bij_vereniging.ver_nr))
                    sporter.bij_vereniging = None
                    self.count_wijzigingen += 1
                    moet_opslaan = True


            if not self.dryrun:
                print('moet_blokkeren=%s' % moet_blokkeren)
                print('moet_opslaan=%s' % moet_opslaan)
                print('data_is_valid=%s' % data_is_valid)
                print('soort_lid=%s' % soort_lid)
                _dump_sporter(sporter)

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
        #self._verwijder_sporters(self._alle_lid_nrs)


# end of file
