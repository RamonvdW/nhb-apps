# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.conf import settings
from Account.models import Account
from Functie.operations import koppel_account_aan_functie_sec
from ImportCRM.import_base import ImportCrmBase
from Secretaris.models import Secretaris
from Vereniging.models import Vereniging
# from .import_functies import ImportCrmFuncties        # circular import
# from .import_sporters import ImportCrmSporters        # circular import

EXPECTED_CLUB_KEYS = ('region_number', 'club_number', 'name', 'prefix', 'email', 'website', 'address', 'location_name',
                      'coc_number', 'iban', 'bic', 'member_from', 'member_until')
OPTIONAL_CLUB_KEYS = ('smoke_free_status', 'has_disabled_facilities', 'postal_code', 'phone_business', 'phone_private',
                      'phone_mobile', 'iso_abbr', 'latitude', 'longitude', 'secretaris', 'member_admins',
                      'date_of_establishment')


class ImportCrmSecretaris(ImportCrmBase):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.count_clubs = 0
        self.count_sec_no_account = 0

        self._import_verenigingen = None
        self._import_functies = None
        self._import_sporters = None

        self._cache_sec = dict()        # [ver_nr] = Secretaris()
        self._cache_account = dict()    # [username] = Account()
        self._vul_cache()

    def zet_refs(self, import_verenigingen, import_functies, import_sporters):
        self._import_verenigingen = import_verenigingen
        self._import_functies = import_functies
        self._import_sporters = import_sporters

    def _vind_of_maak_sec(self, ver: Vereniging) -> Secretaris:
        sec = self._cache_sec.get(ver.ver_nr, None)
        if not sec:
            # maak een nieuw record aan
            sec = Secretaris.objects.create(vereniging=ver)
            self._cache_sec[ver.ver_nr] = sec
        return sec

    def vind_sec(self, ver: Vereniging) -> Secretaris | None:
        return self._cache_sec.get(ver.ver_nr, None)

    def _vind_account(self, username):
        try:
            account = self._cache_account[str(username)]
        except KeyError:
            account = None
        return account

    def _vul_cache(self):
        # vereniging 8000 komt niet voor in de CRM data
        skip_ver_nrs = (settings.EXTERN_VER_NR,)

        for sec in (Secretaris
                    .objects
                    .select_related('vereniging')
                    .prefetch_related('sporters')
                    .all()):
            self._cache_sec[sec.vereniging.ver_nr] = sec
        # for

        for account in Account.objects.all():
            self._cache_account[account.username] = account
        # for

    def importeer(self, data: list):
        """ voor elke club, koppel de secretaris aan een Sporter """

        for club in data:
            ver_nr = club['club_number']

            ver_tot = club['member_until']
            if ver_tot != '9999-12-31':
                # vereniging is afgemeld - ignore
                continue

            obj = self._import_verenigingen.vind_vereniging(ver_nr)
            if not obj:
                continue

            ver_secretarissen = list()
            for sec in club['secretaris']:
                sec_lid_nr = sec['member_number']
                sporter = self._import_sporters.vind_sporter(sec_lid_nr)
                if not sporter:
                    self.out_error('Kan secretaris %s van vereniging %s niet vinden' % (sec_lid_nr, ver_nr))
                else:
                    if sporter.bij_vereniging is None or sporter.bij_vereniging != obj:
                        self.out_warning('Secretaris %s is geen lid bij vereniging %s' % (sporter.lid_nr, ver_nr))

                    ver_secretarissen.append(sporter)
            # for

            # zoek het Secretaris-record op
            sec = self._vind_of_maak_sec(obj)

            lid_nrs_oud = [sporter.lid_nr for sporter in sec.sporters.all()]
            lid_nrs_new = [sporter.lid_nr for sporter in ver_secretarissen]

            if set(lid_nrs_oud) != set(lid_nrs_new):

                str_oud = "+".join([str(lid_nr) for lid_nr in lid_nrs_oud])
                if str_oud == '':
                    str_oud = 'geen'
                str_new = "+".join([str(lid_nr) for lid_nr in lid_nrs_new])
                if str_new == '':
                    str_new = 'geen'

                self.out_info('Vereniging %s secretarissen: %s --> %s' % (ver_nr, str_oud, str_new))

                self.count_wijzigingen += 1

                if not self.dryrun:
                    sec.sporters.set(ver_secretarissen)

            # forceer de juiste secretarissen in de SEC functie
            functie_sec = self._import_functies.vind_functie('SEC', 'Secretaris vereniging %s' % ver_nr)
            if functie_sec:
                functie_account_pks = list(functie_sec.accounts.values_list('pk', flat=True))
                sec_account_pks = list()
                for sporter in ver_secretarissen:
                    account = self._vind_account(sporter.lid_nr)
                    if not account:
                        # SEC heeft nog geen account
                        # self.stdout.write("[INFO] Secretaris %s van vereniging %s heeft nog geen account" % (
                        #                         sporter.lid_nr, obj.ver_nr))
                        self.count_sec_no_account += 1
                    else:
                        if account.pk in functie_account_pks:
                            sec_account_pks.append(account.pk)
                        else:
                            # nog niet gekoppeld
                            if koppel_account_aan_functie_sec(obj, account, self.dryrun):
                                self.out_info(
                                    "Secretaris %s van vereniging %s is gekoppeld aan SEC functie en krijgt een e-mail" % (
                                            sporter.lid_nr, obj.ver_nr))
                                sec_account_pks.append(account.pk)
                            else:
                                self.out_warning("Secretaris %s van vereniging %s heeft nog geen bevestigd e-mailadres" % (
                                        sporter.lid_nr, obj.ver_nr))
                # for

                for account in functie_sec.accounts.all():
                    if account.pk not in sec_account_pks:
                        self.out_info("Account %s wordt losgekoppeld van de rol %s" % (
                                            account.username, functie_sec.beschrijving))
                        if not self.dryrun:
                            functie_sec.accounts.remove(account)
                # for
        # for

# end of file
