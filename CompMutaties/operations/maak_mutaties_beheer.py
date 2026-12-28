# -*- coding: utf-8 -*-

#  Copyright (c) 2025-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

""" helper functies die een MutatieVerzoek aanmaken en de achtergrondtaak vragen deze te verwerken """

from Competitie.models import Competitie
from CompMutaties.definities import (MUTATIE_COMPETITIE_OPSTARTEN, MUTATIE_AG_VASTSTELLEN,
                                     MUTATIE_DOORZETTEN_REGIO_NAAR_RK,
                                     MUTATIE_KAMP_INDIV_DOORZETTEN_NAAR_BK, MUTATIE_KAMP_TEAMS_DOORZETTEN_NAAR_BK,
                                     MUTATIE_KAMP_INDIV_AFSLUITEN, MUTATIE_KAMP_TEAMS_AFSLUITEN)
from CompMutaties.models import MutatieVerzoek
from .ping_achtergrondtaak import ping_competitie_achtergrondtaak


def maak_mutatie_competitie_opstarten(door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_COMPETITIE_OPSTARTEN,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


def maak_mutatie_ag_vaststellen(comp: Competitie, door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_AG_VASTSTELLEN,
                        competitie=comp,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


def maak_mutatie_doorzetten_regio_naar_rk(comp: Competitie, door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_DOORZETTEN_REGIO_NAAR_RK,
                        competitie=comp,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


def maak_mutatie_kamp_indiv_doorzetten_naar_bk(comp: Competitie, door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_KAMP_INDIV_DOORZETTEN_NAAR_BK,
                        competitie=comp,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


def maak_mutatie_kamp_teams_doorzetten_naar_bk(comp: Competitie, door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_KAMP_TEAMS_DOORZETTEN_NAAR_BK,
                        competitie=comp,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


def maak_mutatie_kamp_indiv_afsluiten(comp: Competitie, door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_KAMP_INDIV_AFSLUITEN,
                        competitie=comp,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


def maak_mutatie_kamp_teams_afsluiten(comp: Competitie, door_str: str, snel: bool):

    mutatie = MutatieVerzoek.objects.create(
                        mutatie=MUTATIE_KAMP_TEAMS_AFSLUITEN,
                        competitie=comp,
                        door=door_str)

    ping_competitie_achtergrondtaak(mutatie, snel)


# end of file
