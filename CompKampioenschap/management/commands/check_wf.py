# -*- coding: utf-8 -*-

#  Copyright (c) 2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.core.management.base import BaseCommand
from Competitie.models import Competitie, CompetitieIndivKlasse
from CompKampioenschap.operations.importeer_uitslag_indiv import ImporteerSheetUitslagIndiv
from CompLaagBond.models import KampBK
from CompLaagRayon.models import KampRK
from GoogleDrive.models import Bestand
import time


class Command(BaseCommand):
    help = "Check wedstrijdformulieren (google sheet)"

    def _check_wf(self, bestand: Bestand):
        self.stdout.write('{check_wf} [%sm %s/%s] %s' % (bestand.afstand,
                                                         bestand.begin_jaar, bestand.begin_jaar + 1,
                                                         bestand.fname))

        if bestand.is_bk:
            qset = KampBK.objects.all()
        else:
            qset = KampRK.objects.filter(rayon__rayon_nr=bestand.rayon_nr)

        kamp = qset.filter(competitie__afstand=bestand.afstand, competitie__begin_jaar=bestand.begin_jaar).first()

        indiv_klasse = CompetitieIndivKlasse.objects.filter(pk=bestand.klasse_pk).first()
        if not indiv_klasse:
            # Let op: kan komen door bestanden van vorige seizoen met klassen van huidige seizoen
            self.stdout.write('[ERROR] Kan CompetitieIndivKlasse met pk %s niet vinden' % bestand.klasse_pk)
            return

        imp = ImporteerSheetUitslagIndiv(kamp, indiv_klasse)
        imp.lees_sheet(bestand)
        if imp.bevat_fout:
            for regels in imp.blokjes_info:
                for regel in regels:
                    self.stdout.write('{check_wf} %s' % regel)
                # for
            # for

    def handle(self, *args, **options):
        # bepaal het nieuwste competitie jaar
        comp = Competitie.objects.order_by('begin_jaar').first()
        if not comp:
            self.stdout.write('[ERROR] Geen competitie gevonden')
            return
        self.stdout.write('[INFO] Competitie seizoen: %s/%s' % (comp.begin_jaar, comp.begin_jaar + 1))

        try:
            for bestand in Bestand.objects.filter(begin_jaar=comp.begin_jaar):
                self._check_wf(bestand)
                time.sleep(5)       # prevent quota overrun
            # for

        except KeyboardInterrupt:
            pass

# end of file
