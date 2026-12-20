# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.utils import timezone
from Mailer.operations import mailer_email_is_valide
from Overig.helpers import maak_unaccented
from Sporter.models import Sporter
from Vereniging.models import Vereniging
from .import_verenigingen import ImportCrmVerenigingen
import datetime
import enum


def get_vereniging_str(ver: Vereniging | None):
    if not ver:
        return "'geen'"
    return "[%s] %s" % (ver.ver_nr, ver.naam)


class SoortLid(enum.Enum):
    KAN_NIET_BEPALEN = 0
    GEBLOKKEERD_LID = 1     # niets meer laten doen in MH
    TOEKOMSTIG_LID = 2      # wordt in de toekomst pas actief
    ACTIEF_LID = 3          # actief nu en in de toekomst
    TOT_EINDE_JAAR = 4      # tot einde van het jaar actief houden
    AFGEMELD_LID = 5        # was tot ergens in het verleden lid
    LANG_AFGEMELD_LID = 6   # verwijderen


class MemberParser:

    """ parse + check velden uit een CRM "members" element + Sporter velden bijwerken """

    def __init__(self,
                 member: dict,
                 sporter: Sporter,
                 lidmaatschap_jaar,
                 is_nieuw: bool,
                 import_verenigingen: ImportCrmVerenigingen,
                 error_fnc, warn_fnc, info_fnc,
                 verbose: bool=False):

        self.verbose = verbose
        self.member: dict = member          # uit de CRM
        self.sporter: Sporter = sporter     # bestaand record of nieuw, leeg en nog niet opgeslagen
        self.is_nieuw = is_nieuw            # geen delta's rapporteren voor nieuwe leden
        self.soort_lid = SoortLid.KAN_NIET_BEPALEN     # wordt gezet door bepaal_soort_lid

        self.date_now = timezone.now().date()
        self.lidmaatschap_jaar = lidmaatschap_jaar

        self._import_verenigingen = import_verenigingen

        self.data_is_valid = True           # False = self.sporter kan niet opgeslagen worden
        self.moet_opslaan = False
        self.moet_blokkeren = False

        self.count_wijzigingen = 0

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
                return new_achternaam

        return achternaam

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
                self.data_is_valid = False
                return

        lid_achternaam = self.member['name']
        if not lid_achternaam:
            self.out_error_lid("heeft geen achternaam")
            self.data_is_valid = False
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
            if not self.is_nieuw:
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
            if not self.is_nieuw:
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
            if not self.is_nieuw:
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
            if not self.is_nieuw:
                self.out_info_lid('geslacht: %s --> %s' % (self.sporter.geslacht, lid_geslacht))
            self.sporter.geslacht = lid_geslacht
            self.count_wijzigingen += 1
            self.moet_opslaan = True

            if not self.is_nieuw:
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
            if not self.is_nieuw:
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
            # het zijn er te veel, dus hier niet melden
            # caller telt het aantal lege e-mailadressen
            if self.verbose:
                self.out_warning_lid('heeft geen valide e-mail (%s)' % lid_email)
            lid_email = ""  # convert invalid email to no email

        if self.sporter.email != lid_email:
            if not self.is_nieuw:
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
            if not self.is_nieuw:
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
            if not self.is_nieuw:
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
            if not self.is_nieuw:
                self.out_info_lid('telefoonnummer %s --> %s' % (repr(self.sporter.telefoon), repr(lid_tel_nr)))
            self.sporter.telefoon = lid_tel_nr
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    @staticmethod
    def _corrigeer_geboorteplaats(plaats):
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

    def _verwerk_geboorteplaats(self):
        lid_geboorteplaats = self.member['birthplace']
        if not lid_geboorteplaats:
            lid_geboorteplaats = ''     # vervang None to lege string
        else:
            lid_geboorteplaats = self._corrigeer_geboorteplaats(lid_geboorteplaats)

        if self.sporter.geboorteplaats != lid_geboorteplaats:
            if not self.is_nieuw:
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
            if not self.is_nieuw:
                self.out_info_lid('wa_id %s --> %s' % (repr(self.sporter.wa_id), repr(lid_wa_id)))
            self.sporter.wa_id = lid_wa_id
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def _verwerk_lid_sinds(self):
        datum_str = self.member['member_from']
        if not datum_str:
            self.out_warning_lid('is actief maar heeft geen member_from')
            return

        try:
            lid_sinds = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
        except (ValueError, TypeError):
            self.out_error_lid('heeft geen valide member_from: %s' % repr(datum_str))
            return

        if self.sporter.sinds_datum != lid_sinds:
            if not self.is_nieuw:
                self.out_info_lid('sinds_datum %s --> %s' % (self.sporter.sinds_datum.strftime('%Y-%m-%d'),
                                                             lid_sinds.strftime('%Y-%m-%d')))
            self.sporter.sinds_datum = lid_sinds
            self.count_wijzigingen += 1
            self.moet_opslaan = True

    def verwerk_vereniging(self):
        # bepaal de vereniging
        lid_ver_nr = self.member['club_number']
        if lid_ver_nr:
            lid_ver = self._import_verenigingen.vind_vereniging(lid_ver_nr)
            if not lid_ver:
                self.data_is_valid = False
                self.out_error_lid('kan vereniging %s niet vinden' % repr(lid_ver_nr))
                # self.out_info_lid('soort_lid=%s' % self.soort_lid)
        else:
            lid_ver = None

        if self.sporter.bij_vereniging != lid_ver:
            if self.sporter.bij_vereniging:
                if lid_ver:
                    self.out_info_lid('overstap van vereniging %s naar %s' % (
                                        get_vereniging_str(self.sporter.bij_vereniging),
                                        get_vereniging_str(lid_ver)))
                    self.sporter.bij_vereniging = lid_ver
                    self.count_wijzigingen += 1
                    self.moet_opslaan = True
                else:
                    # als het lid uitgeschreven wordt in het CRM houden we de oude vereniging
                    # vast, tot het einde van het lidmaatschap jaar.
                    # dit voorkomt blokkeren en geen toegang tot de diensten tijdens een overschrijving
                    if self.sporter.lid_tot_einde_jaar == self.lidmaatschap_jaar:
                        # vereniging vasthouden
                        # is_actief_lid op True laten staan
                        pass
                    else:
                        # aanroeper past vereniging aan naar None en zet is_actief_lid op False
                        self.moet_blokkeren = True

            else:
                # sporter begint bij een vereniging
                self.out_info_lid('aangemeld bij vereniging %s' % get_vereniging_str(lid_ver))
                self.sporter.bij_vereniging = lid_ver
                self.sporter.lid_tot_einde_jaar = self.lidmaatschap_jaar
                self.sporter.is_actief_lid = True
                self.count_wijzigingen += 1
                self.moet_opslaan = True

    def bepaal_soort_lid(self):
        """ JSON velden (string, except):
             'blocked':             bool                    True --> SoortLid.GEBLOKKEERD_LID
             'date_of_death':       null of YYYY-MM-DD      datum --> SoortLid.AFGEMELD_LID / LANG_AFGEMELD_LID

             // meest recente lidmaatschap:
             'club_number':              int,                   nooit None
             'member_club_from':         string YYYY-MM-DD      None              --> SoortLid.TOEKOMSTIG_LID
                                                                datum in toekomst --> SoortLid.TOEKOMSTIG_LID
             'member_club_until':        string YYYY-MM-DD      "9999-12-31"       --> nog lid
                                                                in de toekomst     --> nog lid
                                                                dit jaar afgemeld  --> SoortLid.TOT_EINDE_JAAR
                                                                >twee jaar geleden --> SoortLid.LANG_AFGEMELD_LID
                                                                anders             --> SoortLid.AFGEMELD_LID

             blocked  date_of_death  member_club_until  member_club_from  SoortLid           is_valid
             -------  -------------  -----------------  ----------------  -----------------  ---------
             True     -              -                 -                  GEBLOKKEERD_LID    True
             False    XXXX           -                 -                  AFGEMELD_LID       True + error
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

        lid_blocked = self.member['blocked']
        if lid_blocked:
            self.soort_lid = SoortLid.GEBLOKKEERD_LID
            return

        # overleden lid (variant van geblokkeerd)
        datum_str = self.member['date_of_death']
        if datum_str:
            self.soort_lid = SoortLid.AFGEMELD_LID

            if not self.sporter.is_overleden:
                self.sporter.is_overleden = True
                self.count_wijzigingen += 1
                self.moet_opslaan = True

            try:
                lid_overleden_datum = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
            except (ValueError, TypeError):
                self.out_error_lid('heeft geen valide datum van overlijden: %s' % repr(datum_str))
            else:
                # self.out_info_lid('is overleden op %s' % lid_overleden_datum)
                if lid_overleden_datum.year != self.date_now.year:
                    self.soort_lid = SoortLid.LANG_AFGEMELD_LID

            return

        datum_str = self.member['member_club_until']
        if datum_str is None:
            # None = nog niet lid bij een vereniging
            self.soort_lid = SoortLid.TOEKOMSTIG_LID
            return

        if datum_str != '9999-12-31':
            # analyseer de einddatum
            try:
                lid_tot = datetime.datetime.strptime(datum_str, "%Y-%m-%d")
            except (ValueError, TypeError):
                self.out_error_lid('heeft foutieve member_club_until: %s' % repr(datum_str))
                self.soort_lid = SoortLid.KAN_NIET_BEPALEN
                return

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
                    self.soort_lid = SoortLid.LANG_AFGEMELD_LID
                    return

                if self.sporter.lid_tot_einde_jaar == self.lidmaatschap_jaar:
                    self.soort_lid = SoortLid.TOT_EINDE_JAAR
                    return

                self.soort_lid = SoortLid.AFGEMELD_LID
                return

        # actief lid
        # analyseer vanaf wanneer
        datum_str = self.member['member_club_from']
        if not datum_str:
            self.out_warning_lid('is actief maar heeft geen member_club_from')
            self.soort_lid = SoortLid.KAN_NIET_BEPALEN
            return

        try:
            lid_sinds = datetime.datetime.strptime(datum_str, "%Y-%m-%d").date()  # YYYY-MM-DD
        except (ValueError, TypeError):
            self.out_error_lid('heeft geen valide member_club_from: %s' % repr(datum_str))
            self.soort_lid = SoortLid.KAN_NIET_BEPALEN
            return

        if lid_sinds > self.date_now:
            self.out_info_lid('lidmaatschap gaat pas in op datum: %s' % repr(datum_str))
            self.soort_lid =SoortLid.TOEKOMSTIG_LID
            return

        self.soort_lid = SoortLid.ACTIEF_LID

    def verwerk(self):
        try:
            self._verwerk_naam_en_erelid()
            self._verwerk_geslacht()
            self._verwerk_telefoonnummer()
            self._verwerk_geboorteplaats()
            self._verwerk_geboortedatum()
            self._verwerk_para_code()
            self._verwerk_adres()
            self._verwerk_wa_id()
            self._verwerk_email()
            self._verwerk_lid_sinds()
        except KeyError as exc:
            raise KeyError('%s (in member data voor lid %s)' % (str(exc), self.sporter.lid_nr))

# end of file
