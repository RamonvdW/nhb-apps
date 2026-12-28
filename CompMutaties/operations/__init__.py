# -*- coding: utf-8 -*-

#  Copyright (c) 2021-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from .maak_mutaties_beheer import (maak_mutatie_competitie_opstarten, maak_mutatie_ag_vaststellen,
                                   maak_mutatie_doorzetten_regio_naar_rk, maak_mutatie_kamp_indiv_doorzetten_naar_bk,
                                   maak_mutatie_kamp_teams_doorzetten_naar_bk, maak_mutatie_kamp_indiv_afsluiten,
                                   maak_mutatie_kamp_teams_afsluiten)
from .maak_mutaties_regio import maak_mutatie_regio_team_ronde, maak_mutatie_scores_extern_ophalen
from .maak_mutaties_kamp import (maak_mutatie_wedstrijdformulieren_aanmaken, aanmaken_wedstrijdformulieren_is_pending,
                                 maak_mutatie_update_dirty_wedstrijdformulieren)
from .maak_mutaties_rk import (maak_mutatie_kamp_aanmelden_rk_indiv, maak_mutatie_kamp_afmelden_rk_indiv,
                               maak_mutatie_kamp_rk_wijzig_indiv_cut, maak_mutatie_kamp_rk_wijzig_teams_cut,
                               maak_mutatie_kamp_rk_teams_nummeren, maak_mutatie_extra_rk_deelnemer)
from .maak_mutaties_bk import (maak_mutatie_kamp_aanmelden_bk_indiv, maak_mutatie_kamp_afmelden_bk_indiv,
                               maak_mutatie_kamp_bk_wijzig_cut, maak_mutatie_kamp_bk_teams_nummeren,
                               maak_mutatie_verplaats_bk_deelnemer_kleine_klasse)
from .ping_achtergrondtaak import ping_competitie_achtergrondtaak

__all__ = [
    # beheer
    'maak_mutatie_competitie_opstarten',
    'maak_mutatie_ag_vaststellen',
    'maak_mutatie_doorzetten_regio_naar_rk',
    'maak_mutatie_kamp_indiv_doorzetten_naar_bk',
    'maak_mutatie_kamp_teams_doorzetten_naar_bk',
    'maak_mutatie_kamp_indiv_afsluiten',
    'maak_mutatie_kamp_teams_afsluiten',
    # regio
    'maak_mutatie_regio_team_ronde',
    'maak_mutatie_scores_extern_ophalen',
    # kamp
    'maak_mutatie_wedstrijdformulieren_aanmaken',
    'aanmaken_wedstrijdformulieren_is_pending',
    'maak_mutatie_update_dirty_wedstrijdformulieren',
    # rk
    'maak_mutatie_kamp_aanmelden_rk_indiv',
    'maak_mutatie_kamp_afmelden_rk_indiv',
    'maak_mutatie_kamp_rk_wijzig_indiv_cut',
    'maak_mutatie_kamp_rk_wijzig_teams_cut',
    'maak_mutatie_kamp_rk_teams_nummeren',
    'maak_mutatie_extra_rk_deelnemer',
    # bk
    'maak_mutatie_kamp_aanmelden_bk_indiv',
    'maak_mutatie_kamp_afmelden_bk_indiv',
    'maak_mutatie_kamp_bk_wijzig_cut',
    'maak_mutatie_kamp_bk_teams_nummeren',
    'maak_mutatie_verplaats_bk_deelnemer_kleine_klasse',
    # ping
    'ping_competitie_achtergrondtaak',
]

# end of file
