# -*- coding: utf-8 -*-

#  Copyright (c) 2024-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import migrations, models
from BasisTypen.definities import ORGANISATIE_WA
from Spelden.definities import (SPELD_DISCIPLINE_OUTDOOR, SPELD_DISCIPLINE_INDOOR, SPELD_DISCIPLINE_VELD,
                                SPELD_CATEGORIE_WA_STER_R, SPELD_CATEGORIE_WA_STER_ZILVER_R,
                                SPELD_CATEGORIE_WA_STER_C, SPELD_CATEGORIE_WA_STER_ZILVER_C,
                                SPELD_CATEGORIE_WA_TARGET_AWARD, SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
                                SPELD_CATEGORIE_WA_ARROWHEAD, SPELD_CATEGORIE_WA_ARROWHEAD_2024,
                                SPELD_CATEGORIE_WA_BEGINNER_AWARD,
                                SPELD_CATEGORIE_NL_GRAADSPELD_INDOOR, SPELD_CATEGORIE_NL_GRAADSPELD_OUTDOOR,
                                SPELD_CATEGORIE_NL_GRAADSPELD_VELD, SPELD_CATEGORIE_NL_GRAADSPELD_SHORT_METRIC,
                                SPELD_CATEGORIE_NL_GRAADSPELD_ALGEMEEN, SPELD_CATEGORIE_NL_TUSSENSPELD)


def maak_spelden_wa_ster(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    boog_klas = apps.get_model('BasisTypen', 'BoogType')

    boog_r = boog_klas.objects.get(afkorting='R')
    boog_c = boog_klas.objects.get(afkorting='C')

    bulk = [
        # WA ster, Recurve
        speld_klas(
            volgorde=1001,
            categorie=SPELD_CATEGORIE_WA_STER_R,
            beschrijving="WA Ster Recurve 1000",
            pas_code="R1000",
            boog_type=boog_r),
        speld_klas(
            volgorde=1002,
            categorie=SPELD_CATEGORIE_WA_STER_R,
            beschrijving="WA Ster Recurve 1100",
            pas_code="R1100",
            boog_type=boog_r),
        speld_klas(
            volgorde=1003,
            categorie=SPELD_CATEGORIE_WA_STER_R,
            beschrijving="WA Ster Recurve 1200",
            pas_code="R1200",
            boog_type=boog_r),
        speld_klas(
            volgorde=1004,
            categorie=SPELD_CATEGORIE_WA_STER_R,
            beschrijving="WA Ster Recurve 1300",
            pas_code="R1300",
            boog_type=boog_r),
        speld_klas(
            volgorde=1005,
            categorie=SPELD_CATEGORIE_WA_STER_R,
            beschrijving="WA Ster Recurve 1350",
            pas_code="R1350",
            boog_type=boog_r),
        speld_klas(
            volgorde=1006,
            categorie=SPELD_CATEGORIE_WA_STER_R,
            beschrijving="WA Ster Recurve 1400",
            pas_code="R1400",
            boog_type=boog_r),

        # WA ster, Compound
        speld_klas(
            volgorde=1011,
            categorie=SPELD_CATEGORIE_WA_STER_C,
            beschrijving="WA Ster Compound 1000",
            pas_code="C1000",
            boog_type=boog_c),
        speld_klas(
            volgorde=1012,
            categorie=SPELD_CATEGORIE_WA_STER_C,
            beschrijving="WA Ster Compound 1100",
            pas_code="C1100",
            boog_type=boog_c),
        speld_klas(
            volgorde=1013,
            categorie=SPELD_CATEGORIE_WA_STER_C,
            beschrijving="WA Ster Compound 1200",
            pas_code="C1200",
            boog_type=boog_c),
        speld_klas(
            volgorde=1014,
            categorie=SPELD_CATEGORIE_WA_STER_C,
            beschrijving="WA Ster Compound 1300",
            pas_code="C1300",
            boog_type=boog_c),
        speld_klas(
            volgorde=1015,
            categorie=SPELD_CATEGORIE_WA_STER_C,
            beschrijving="WA Ster Compound 1350",
            pas_code="C1350",
            boog_type=boog_c),
        speld_klas(
            volgorde=1016,
            categorie=SPELD_CATEGORIE_WA_STER_C,
            beschrijving="WA Ster Compound 1400",
            pas_code="C1400",
            boog_type=boog_c),

        # WA zilveren ster, Recurve
        speld_klas(
            volgorde=1201,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_R,
            beschrijving="WA Zilveren ster Recurve 1000",
            pas_code="R1000Z",
            boog_type=boog_r),
        speld_klas(
            volgorde=1202,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_R,
            beschrijving="WA Zilveren ster Recurve 1100",
            pas_code="R1100Z",
            boog_type=boog_r),
        speld_klas(
            volgorde=1203,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_R,
            beschrijving="WA Zilveren ster Recurve 1200",
            pas_code="R1200Z",
            boog_type=boog_r),
        speld_klas(
            volgorde=1204,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_R,
            beschrijving="WA Zilveren ster Recurve 1300",
            pas_code="R1300Z",
            boog_type=boog_r),
        speld_klas(
            volgorde=1205,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_R,
            beschrijving="WA Zilveren ster Recurve 1350",
            pas_code="R1350Z",
            boog_type=boog_r),
        speld_klas(
            volgorde=1206,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_R,
            beschrijving="WA Zilveren ster Recurve 1400",
            pas_code="R1400Z",
            boog_type=boog_r),

        # WA zilveren ster, Compound
        speld_klas(
            volgorde=1211,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_C,
            beschrijving="WA Zilveren ster Compound 1000",
            pas_code="C1000Z",
            boog_type=boog_c),
        speld_klas(
            volgorde=1212,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_C,
            beschrijving="WA Zilveren ster Compound 1100",
            pas_code="C1100Z",
            boog_type=boog_c),
        speld_klas(
            volgorde=1213,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_C,
            beschrijving="WA Zilveren ster Compound 1200",
            pas_code="C1200Z",
            boog_type=boog_c),
        speld_klas(
            volgorde=1214,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_C,
            beschrijving="WA Zilveren ster Compound 1300",
            pas_code="C1300Z",
            boog_type=boog_c),
        speld_klas(
            volgorde=1215,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_C,
            beschrijving="WA Zilveren ster Compound 1350",
            pas_code="C1350Z",
            boog_type=boog_c),
        speld_klas(
            volgorde=1216,
            categorie=SPELD_CATEGORIE_WA_STER_ZILVER_C,
            beschrijving="WA Zilveren ster Compound 1400",
            pas_code="C1400Z",
            boog_type=boog_c),
    ]

    speld_klas.objects.bulk_create(bulk)


def maak_spelden_wa_arrowhead(apps, _):

    """
        De arrowhead spelden zien opnieuw gedefinieerd in 2024
        Zie https://extranet.worldarchery.sport/documents/index.php/Rules/Bylaws/English/2023-2025/01_EB_Berlin_26_July_2023/Bylaw_2_-_arrowhead_awards.pdf

    """

    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')

    # oude arrowhead spelden (voor 2024)
    bulk = [
        # WA arrowhead
        speld_klas(
            volgorde=2001,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Groen",
            pas_code="AH-GROEN"),
        speld_klas(
            volgorde=2002,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Bruin",
            pas_code="AH-BRUIN"),
        speld_klas(
            volgorde=2003,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Grijs",
            pas_code="AH-GRIJS"),
        speld_klas(
            volgorde=2004,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Zwart",
            pas_code="AH-ZWART"),
        speld_klas(
            volgorde=2005,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Wit",
            pas_code="AH-WIT"),
        speld_klas(
            volgorde=2006,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Zilver",
            pas_code="AH-ZILVER"),
        speld_klas(
            volgorde=2007,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD,
            beschrijving="WA Arrowhead Goud",
            pas_code="AH-GOUD"),
    ]
    speld_klas.objects.bulk_create(bulk)

    # nieuwe arrowhead spelden (sinds 2024)
    bulk = [
        speld_klas(
            volgorde=2010,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD_2024,
            beschrijving="WA Arrowhead 2024 Groen",
            pas_code="AH24-GROEN"),
        speld_klas(
            volgorde=2011,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD_2024,
            beschrijving="WA Arrowhead 2024 Grijs",
            pas_code="AH24-GRIJS"),
        speld_klas(
            volgorde=2012,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD_2024,
            beschrijving="WA Arrowhead 2024 Wit",
            pas_code="AH24-WIT"),
        speld_klas(
            volgorde=2013,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD_2024,
            beschrijving="WA Arrowhead 2024 Zwart",
            pas_code="AH24-ZWART"),
        speld_klas(
            volgorde=2014,
            categorie=SPELD_CATEGORIE_WA_ARROWHEAD_2024,
            beschrijving="WA Arrowhead 2024 Goud",
            pas_code="AH24-GOUD"),
    ]
    speld_klas.objects.bulk_create(bulk)


def maak_spelden_wa_target_awards(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')

    bulk = [
        # WA target award
        speld_klas(
            volgorde=3001,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD,
            beschrijving="WA Target Award Wit",
            pas_code="TA-WIT"),
        speld_klas(
            volgorde=3002,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD,
            beschrijving="WA Target Award Zwart",
            pas_code="TA-ZWART"),
        speld_klas(
            volgorde=3003,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD,
            beschrijving="WA Target Award Blauw",
            pas_code="TA-BLAUW"),
        speld_klas(
            volgorde=3004,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD,
            beschrijving="WA Target Award Rood",
            pas_code="TA-ROOD"),
        speld_klas(
            volgorde=3005,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD,
            beschrijving="WA Target Award Goud",
            pas_code="TA-GOUD"),
        speld_klas(
            volgorde=3006,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD,
            beschrijving="WA Target Award Purper",
            pas_code="TA-PURPER"),

        # WA zilveren target award
        speld_klas(
            volgorde=3101,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
            beschrijving="WA Zilveren Target Award Wit",
            pas_code="ZTA-WIT"),
        speld_klas(
            volgorde=3102,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
            beschrijving="WA Zilveren Target Award Zwart",
            pas_code="ZTA-ZWART"),
        speld_klas(
            volgorde=3103,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
            beschrijving="WA Zilveren Target Award Blauw",
            pas_code="ZTA-BLAUW"),
        speld_klas(
            volgorde=3104,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
            beschrijving="WA Zilveren Target Award Rood",
            pas_code="ZTA-ROOD"),
        speld_klas(
            volgorde=3105,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
            beschrijving="WA Zilveren Target Award Goud",
            pas_code="ZTA-GOUD"),
        speld_klas(
            volgorde=3106,
            categorie=SPELD_CATEGORIE_WA_TARGET_AWARD_ZILVER,
            beschrijving="WA Zilveren Target Award Purper",
            pas_code="ZTA-PURPER"),
    ]
    speld_klas.objects.bulk_create(bulk)


def maak_spelden_wa_beginner_awards(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')

    bulk = [
        # WA beginner awards
        speld_klas(
            volgorde=6001,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Rode Veer",
            pas_code="RVEER"),
        speld_klas(
            volgorde=6002,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Gouden Veer",
            pas_code="GVEER"),
        speld_klas(
            volgorde=6003,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Witte Pijl",
            pas_code="WPIJL"),
        speld_klas(
            volgorde=6004,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Zwarte Pijl",
            pas_code="ZPIJL"),
        speld_klas(
            volgorde=6005,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Blauwe Pijl",
            pas_code="BPIJL"),
        speld_klas(
            volgorde=6006,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Rode Pijl",
            pas_code="RPIJL"),
        speld_klas(
            volgorde=6007,
            categorie=SPELD_CATEGORIE_WA_BEGINNER_AWARD,
            beschrijving="Gouden Pijl",
            pas_code="GPIJL"),
    ]

    speld_klas.objects.bulk_create(bulk)


def maak_spelden_nl_tussenspelden(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')

    bulk = [
        # NL tussenspelden
        speld_klas(
            volgorde=4001,
            categorie=SPELD_CATEGORIE_NL_TUSSENSPELD,
            beschrijving="KHSN Tussenspeld 950",    # Wit
            pas_code="TS950"),
        speld_klas(
            volgorde=4002,
            categorie=SPELD_CATEGORIE_NL_TUSSENSPELD,
            beschrijving="KHSN Tussenspeld 1050",   # Grijs
            pas_code="TS1050"),
        speld_klas(
            volgorde=4003,
            categorie=SPELD_CATEGORIE_NL_TUSSENSPELD,
            beschrijving="KHSN Tussenspeld 1150",   # Zwart
            pas_code="TS1150"),
        speld_klas(
            volgorde=4004,
            categorie=SPELD_CATEGORIE_NL_TUSSENSPELD,
            beschrijving="KHSN Tussenspeld 1250",   # Blauw
            pas_code="TS1250"),
    ]
    speld_klas.objects.bulk_create(bulk)


def maak_spelden_nl_graadspelden(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')

    bulk = [
        # Indoor
        speld_klas(
            volgorde=5001,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_INDOOR,
            beschrijving="3e graad Indoor",             # laagste niveau
            pas_code="3GI"),
        speld_klas(
            volgorde=5002,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_INDOOR,
            beschrijving="2e graad Indoor",
            pas_code="2GI"),
        speld_klas(
            volgorde=5003,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_INDOOR,
            beschrijving="1e graad Indoor",             # hoogste niveau
            pas_code="1GI"),

        # Outdoor
        speld_klas(
            volgorde=5101,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_OUTDOOR,
            beschrijving="3e graad Outdoor",            # laagste niveau
            pas_code="3GO"),
        speld_klas(
            volgorde=5102,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_OUTDOOR,
            beschrijving="2e graad Outdoor",
            pas_code="2GO"),
        speld_klas(
            volgorde=5103,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_OUTDOOR,
            beschrijving="1e graad Outdoor",            # hoogste niveau
            pas_code="1GO"),

        # Veld
        speld_klas(
            volgorde=5201,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_VELD,
            beschrijving="3e graad Veld",               # laagste niveau
            pas_code="3GV"),
        speld_klas(
            volgorde=5202,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_VELD,
            beschrijving="2e graad Veld",
            pas_code="2GV"),
        speld_klas(
            volgorde=5203,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_VELD,
            beschrijving="1e graad Veld",               # hoogste niveau
            pas_code="1GV"),

        # Short Metric
        speld_klas(
            volgorde=5301,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_SHORT_METRIC,
            beschrijving="3e graad Short Metric",       # laagste niveau
            pas_code="3GSM"),
        speld_klas(
            volgorde=5302,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_SHORT_METRIC,
            beschrijving="2e graad Short Metric",
            pas_code="2GSM"),
        speld_klas(
            volgorde=5303,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_SHORT_METRIC,
            beschrijving="1e graad Short Metric",       # hoogste niveau
            pas_code="1GSM"),

        # Algemeen
        speld_klas(
            volgorde=5401,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_ALGEMEEN,
            beschrijving="Allroundschutter",            # 3e graad (4 van de 4)
            pas_code="AS"),
        speld_klas(
            volgorde=5402,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_ALGEMEEN,
            beschrijving="Meesterschutter",             # 2e graad (3 van de 4)
            pas_code="MS"),
        speld_klas(
            volgorde=5403,
            categorie=SPELD_CATEGORIE_NL_GRAADSPELD_ALGEMEEN,
            beschrijving="Grootmeesterschutter",  # 3 van de 4 spelden 1e graad
            pas_code="GM"),
    ]
    speld_klas.objects.bulk_create(bulk)


def maak_voorwaarden_wa_ster_recurve(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    voorwaarden_klas = apps.get_model('Spelden', 'SpeldVoorwaarden')
    boog_klas = apps.get_model('BasisTypen', 'BoogType')
    lkl_klas = apps.get_model('BasisTypen', 'Leeftijdsklasse')

    boog_r = boog_klas.objects.get(afkorting='R')

    spelden = dict()
    for speld in speld_klas.objects.filter(volgorde__in=(1001, 1002, 1003, 1004, 1005, 1006,
                                                         1201, 1202, 1203, 1204, 1205, 1206)):
        spelden[speld.volgorde] = speld
    # for

    lkls = dict()
    for lkl in lkl_klas.objects.filter(organisatie=ORGANISATIE_WA,
                                       volgorde__in=(21, 22, 31, 32, 41, 42, 51, 52)):
        lkls[lkl.volgorde] = lkl
    # for

    soort = "1440-ronde"
    bulk = list()

    # recurve ster
    for volgorde, afstanden in (
            (41, "70, 60, 50, 30"),     # Senioren dames
            (42, "90, 70, 50, 30"),     # Senioren heren
            (31, "70, 60, 50, 30"),     # Onder 21 dames
            (32, "90, 70, 50, 30")):    # Onder 21 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[speld_nr],
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden=afstanden,
                aantal_pijlen=4*36,
                benodigde_score=score)

            for speld_nr, score in [(1001, 1000),       # 1000 ster, recurve
                                    (1002, 1100),       # 1100 ster, recurve
                                    (1003, 1200),       # 1200 ster, recurve
                                    (1004, 1300),       # 1300 ster, recurve
                                    (1005, 1350),       # 1350 ster, recurve
                                    (1006, 1400)]       # 1400 ster, recurve
        ])
    # for

    # recurve zilveren ster
    for volgorde, afstanden in (
            (51, "60, 50, 40, 30"),     # 50+ dames
            (52, "70, 60, 50, 30"),     # 50+ heren
            (21, "60, 50, 40, 30"),     # Onder 18 dames
            (22, "70, 60, 50, 30")):    # Onder 18 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[speld_nr],
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden=afstanden,
                aantal_pijlen=4*36,
                benodigde_score=score)

            for speld_nr, score in [(1201, 1000),       # 1000 zilveren ster, recurve
                                    (1202, 1100),       # 1100 zilveren ster, recurve
                                    (1203, 1200),       # 1200 zilveren ster, recurve
                                    (1204, 1300),       # 1300 zilveren ster, recurve
                                    (1205, 1350),       # 1350 zilveren ster, recurve
                                    (1206, 1400)]       # 1300 zilveren ster, recurve
        ])
    # for

    voorwaarden_klas.objects.bulk_create(bulk)


def maak_voorwaarden_wa_ster_compound(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    voorwaarden_klas = apps.get_model('Spelden', 'SpeldVoorwaarden')
    boog_klas = apps.get_model('BasisTypen', 'BoogType')
    lkl_klas = apps.get_model('BasisTypen', 'Leeftijdsklasse')

    boog_c = boog_klas.objects.get(afkorting='C')

    spelden = dict()
    for speld in speld_klas.objects.filter(volgorde__in=(1011, 1012, 1013, 1014, 1015, 1016,
                                                         1211, 1212, 1213, 1214, 1215, 1216)):
        spelden[speld.volgorde] = speld
    # for

    lkls = dict()
    for lkl in lkl_klas.objects.filter(organisatie=ORGANISATIE_WA, volgorde__in=(21, 22, 31, 32, 41, 42, 51, 52)):
        lkls[lkl.volgorde] = lkl
    # for

    soort = "1440-ronde"
    bulk = list()

    # compound ster
    for volgorde, afstanden in (
            (41, "70, 60, 50, 30"),     # Senioren dames
            (42, "90, 70, 50, 30"),     # Senioren heren
            (31, "70, 60, 50, 30"),     # Onder 21 dames
            (32, "90, 70, 50, 30")):    # Onder 21 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[speld_nr],
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden=afstanden,
                aantal_pijlen=4*36,
                benodigde_score=score)

            for speld_nr, score in [(1011, 1000),       # 1000 zilveren ster, compound
                                    (1012, 1100),       # 1100 zilveren ster, compound
                                    (1013, 1200),       # 1200 zilveren ster, compound
                                    (1014, 1300),       # 1300 zilveren ster, compound
                                    (1015, 1350),       # 1350 zilveren ster, compound
                                    (1016, 1400)]       # 1400 zilveren ster, compound
        ])
    # for

    # compound zilveren ster
    for volgorde, afstanden in (
            (51, "60, 50, 40, 30"),     # 50+ dames
            (52, "70, 60, 50, 30"),     # 50+ heren
            (21, "60, 50, 40, 30"),     # Onder 18 dames
            (22, "70, 60, 50, 30")):    # Onder 18 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[speld_nr],
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden=afstanden,
                aantal_pijlen=4*36,
                benodigde_score=score)

            for speld_nr, score in [(1211, 1000),  # 1000 zilveren ster, compound
                                    (1212, 1100),  # 1100 zilveren ster, compound
                                    (1213, 1200),  # 1200 zilveren ster, compound
                                    (1214, 1300),  # 1300 zilveren ster, compound
                                    (1215, 1350),  # 1350 zilveren ster, compound
                                    (1216, 1400)]  # 1400 zilveren ster, compound
        ])
    # for

    voorwaarden_klas.objects.bulk_create(bulk)


def maak_voorwaarden_wa_target_awards(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    voorwaarden_klas = apps.get_model('Spelden', 'SpeldVoorwaarden')
    boog_klas = apps.get_model('BasisTypen', 'BoogType')
    lkl_klas = apps.get_model('BasisTypen', 'Leeftijdsklasse')

    boog_r = boog_klas.objects.get(afkorting='R')
    boog_c = boog_klas.objects.get(afkorting='C')
    boog_bb = boog_klas.objects.get(afkorting='BB')

    spelden = dict()
    for speld in speld_klas.objects.filter(volgorde__in=(3001, 3002, 3003, 3004, 3005, 3006,
                                                         3101, 3102, 3103, 3104, 3105, 3106)):
        spelden[speld.volgorde] = speld
    # for

    lkls = dict()
    for lkl in lkl_klas.objects.filter(organisatie=ORGANISATIE_WA,
                                       volgorde__in=(21, 22, 31, 32, 41, 42, 51, 52)):
        lkls[lkl.volgorde] = lkl
    # for

    bulk = list()

    # 70m ronde (recurve)
    soort = '70m ronde'
    for volgorde in (
            41,     # 41=SV: Senioren dames
            42,     # 42=SH: Senioren heren
            31,     # 31=JV: Onder 21 dames
            32):    # 32=JH: Onder 21 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[3001],        # wit
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="70",
                aantal_pijlen=2*36,
                benodigde_score=500),
            voorwaarden_klas(
                speld=spelden[3002],        # zwart
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="70",
                aantal_pijlen=2*36,
                benodigde_score=550),
            voorwaarden_klas(
                speld=spelden[3003],        # blauw
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="70",
                aantal_pijlen=2*36,
                benodigde_score=600),
            voorwaarden_klas(
                speld=spelden[3004],        # rood
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="70",
                aantal_pijlen=2*36,
                benodigde_score=650),
            voorwaarden_klas(
                speld=spelden[3005],        # goud
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="70",
                aantal_pijlen=2*36,
                benodigde_score=675),
            voorwaarden_klas(
                speld=spelden[3006],        # purper
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="70",
                aantal_pijlen=2*36,
                benodigde_score=700),
        ])
    # for

    # 900 ronde
    soort = '900 ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]

        for boog in (boog_r, boog_c, boog_bb):
            bulk.extend([
                voorwaarden_klas(
                    speld=spelden[3001],        # wit
                    discipline=SPELD_DISCIPLINE_OUTDOOR,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog,
                    afstanden="60, 50, 40",
                    aantal_pijlen=3*30,
                    benodigde_score=750),
                voorwaarden_klas(
                    speld=spelden[3002],        # zwart
                    discipline=SPELD_DISCIPLINE_OUTDOOR,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog,
                    afstanden="60, 50, 40",
                    aantal_pijlen=3*30,
                    benodigde_score=800),
                voorwaarden_klas(
                    speld=spelden[3003],        # blauw
                    discipline=SPELD_DISCIPLINE_OUTDOOR,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog,
                    afstanden="60, 50, 40",
                    aantal_pijlen=3*30,
                    benodigde_score=830),
                voorwaarden_klas(
                    speld=spelden[3004],        # rood
                    discipline=SPELD_DISCIPLINE_OUTDOOR,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog,
                    afstanden="60, 50, 40",
                    aantal_pijlen=3*30,
                    benodigde_score=860),
                voorwaarden_klas(
                    speld=spelden[3005],        # goud
                    discipline=SPELD_DISCIPLINE_OUTDOOR,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog,
                    afstanden="60, 50, 40",
                    aantal_pijlen=3*30,
                    benodigde_score=875),
                voorwaarden_klas(
                    speld=spelden[3006],        # purper
                    discipline=SPELD_DISCIPLINE_OUTDOOR,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog,
                    afstanden="60, 50, 40",
                    aantal_pijlen=3*30,
                    benodigde_score=890),
            ])
        # for
    # for

    # 25m ronde
    soort = '25m ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]
        afstanden = "25"
        aantal_pijlen = 2 * 30

        for discipline in (SPELD_DISCIPLINE_OUTDOOR, SPELD_DISCIPLINE_INDOOR):
            for boog in (boog_r, boog_c, boog_bb):
                bulk.extend([
                    voorwaarden_klas(
                        speld=spelden[3001],        # wit
                        discipline=discipline,
                        leeftijdsklasse=lkl,
                        wedstrijd_soort=soort,
                        boog_type=boog,
                        afstanden=afstanden,
                        aantal_pijlen=aantal_pijlen,
                        benodigde_score=500),
                    voorwaarden_klas(
                        speld=spelden[3002],        # zwart
                        discipline=discipline,
                        wedstrijd_soort=soort,
                        leeftijdsklasse=lkl,
                        boog_type=boog,
                        afstanden=afstanden,
                        aantal_pijlen=aantal_pijlen,
                        benodigde_score=525),
                    voorwaarden_klas(
                        speld=spelden[3003],        # blauw
                        discipline=discipline,
                        leeftijdsklasse=lkl,
                        wedstrijd_soort=soort,
                        boog_type=boog,
                        afstanden=afstanden,
                        aantal_pijlen=aantal_pijlen,
                        benodigde_score=550),
                    voorwaarden_klas(
                        speld=spelden[3004],        # rood
                        discipline=discipline,
                        leeftijdsklasse=lkl,
                        wedstrijd_soort=soort,
                        boog_type=boog,
                        afstanden=afstanden,
                        aantal_pijlen=aantal_pijlen,
                        benodigde_score=575),
                    voorwaarden_klas(
                        speld=spelden[3005],        # goud
                        discipline=discipline,
                        leeftijdsklasse=lkl,
                        wedstrijd_soort=soort,
                        boog_type=boog,
                        afstanden=afstanden,
                        aantal_pijlen=aantal_pijlen,
                        benodigde_score=585),
                    voorwaarden_klas(
                        speld=spelden[3006],        # purper
                        discipline=discipline,
                        leeftijdsklasse=lkl,
                        wedstrijd_soort=soort,
                        boog_type=boog,
                        afstanden=afstanden,
                        aantal_pijlen=aantal_pijlen,
                        benodigde_score=595),
                ])
            # for
        # for
    # for

    # 18m ronde (recurve)
    soort = '18m ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]
        afstanden = "18"
        aantal_pijlen = 2*30

        for discipline in (SPELD_DISCIPLINE_OUTDOOR, SPELD_DISCIPLINE_INDOOR):
            bulk.extend([
                voorwaarden_klas(
                    speld=spelden[3001],        # wit
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_r,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=500),
                voorwaarden_klas(
                    speld=spelden[3002],        # zwart
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_r,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=525),
                voorwaarden_klas(
                    speld=spelden[3003],        # blauw
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_r,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=550),
                voorwaarden_klas(
                    speld=spelden[3004],        # rood
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_r,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=575),
                voorwaarden_klas(
                    speld=spelden[3005],        # goud
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_r,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=585),
                voorwaarden_klas(
                    speld=spelden[3006],        # purper
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_r,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=595),
            ])
    # for

    # 18m ronde (compound)
    soort = '18m ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]
        afstanden = "18"
        aantal_pijlen = 2*30

        for discipline in (SPELD_DISCIPLINE_OUTDOOR, SPELD_DISCIPLINE_INDOOR):
            bulk.extend([
                voorwaarden_klas(
                    speld=spelden[3001],        # wit
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_c,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=500),
                voorwaarden_klas(
                    speld=spelden[3002],        # zwart
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_c,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=525),
                voorwaarden_klas(
                    speld=spelden[3003],        # blauw
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_c,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=550),
                voorwaarden_klas(
                    speld=spelden[3004],        # rood
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_c,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=575),
                voorwaarden_klas(
                    speld=spelden[3005],        # goud
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_c,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=585),
                voorwaarden_klas(
                    speld=spelden[3006],        # purper
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_c,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=595),
            ])
    # for

    # 18m ronde (barebow)
    soort = 'Barebow 18m ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]
        afstanden = "18"
        aantal_pijlen = 2*30

        for discipline in (SPELD_DISCIPLINE_OUTDOOR, SPELD_DISCIPLINE_INDOOR):
            bulk.extend([
                voorwaarden_klas(
                    speld=spelden[3001],        # wit
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_bb,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=480),
                voorwaarden_klas(
                    speld=spelden[3002],        # zwart
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_bb,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=500),
                voorwaarden_klas(
                    speld=spelden[3003],        # blauw
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_bb,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=520),
                voorwaarden_klas(
                    speld=spelden[3004],        # rood
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_bb,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=540),
                voorwaarden_klas(
                    speld=spelden[3005],        # goud
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_bb,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=550),
                voorwaarden_klas(
                    speld=spelden[3006],        # purper
                    discipline=discipline,
                    wedstrijd_soort=soort,
                    leeftijdsklasse=lkl,
                    boog_type=boog_bb,
                    afstanden=afstanden,
                    aantal_pijlen=aantal_pijlen,
                    benodigde_score=560),
            ])
    # for

    # 50m ronde (barebow)
    soort = 'Barebow 50m ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[3001],        # wit
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_bb,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=480),
            voorwaarden_klas(
                speld=spelden[3002],        # zwart
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_bb,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=500),
            voorwaarden_klas(
                speld=spelden[3003],        # blauw
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_bb,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=550),
            voorwaarden_klas(
                speld=spelden[3004],        # rood
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_bb,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=600),
            voorwaarden_klas(
                speld=spelden[3005],        # goud
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_bb,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=625),
            voorwaarden_klas(
                speld=spelden[3006],        # purper
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_bb,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=640),
        ])
    # for

    # 50m ronde (compound)
    soort = 'Compound 50m ronde'
    for volgorde in (
            41,     # Senioren dames
            42,     # Senioren heren
            31,     # Onder 21 dames
            32):    # Onder 21 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[3001],        # wit
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=500),
            voorwaarden_klas(
                speld=spelden[3002],        # zwart
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=550),
            voorwaarden_klas(
                speld=spelden[3003],        # blauw
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=600),
            voorwaarden_klas(
                speld=spelden[3004],        # rood
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=650),
            voorwaarden_klas(
                speld=spelden[3005],        # goud
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=675),
            voorwaarden_klas(
                speld=spelden[3006],        # purper
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_c,
                afstanden="50",
                aantal_pijlen=2*36,
                benodigde_score=700),
        ])
    # for

    # 60m ronde (recurve)
    soort = '60m ronde'
    for volgorde in (
            51,     # 50+ dames
            52,     # 50+ heren
            21,     # Onder 18 dames
            22):    # Onder 18 heren

        lkl = lkls[volgorde]

        bulk.extend([
            voorwaarden_klas(
                speld=spelden[3101],        # wit, zilveren
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="60",
                aantal_pijlen=2*36,
                benodigde_score=500),
            voorwaarden_klas(
                speld=spelden[3102],        # zwart, zilveren
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="60",
                aantal_pijlen=2*36,
                benodigde_score=550),
            voorwaarden_klas(
                speld=spelden[3103],        # blauw, zilveren
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="60",
                aantal_pijlen=2*36,
                benodigde_score=600),
            voorwaarden_klas(
                speld=spelden[3104],        # rood, zilveren
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="60",
                aantal_pijlen=2*36,
                benodigde_score=650),
            voorwaarden_klas(
                speld=spelden[3105],        # goud, zilveren
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="60",
                aantal_pijlen=2*36,
                benodigde_score=675),
            voorwaarden_klas(
                speld=spelden[3106],        # purper, zilveren
                discipline=SPELD_DISCIPLINE_OUTDOOR,
                wedstrijd_soort=soort,
                leeftijdsklasse=lkl,
                boog_type=boog_r,
                afstanden="60",
                aantal_pijlen=2*36,
                benodigde_score=700),
        ])
    # for

    voorwaarden_klas.objects.bulk_create(bulk)


def maak_voorwaarden_wa_arrowhead(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    voorwaarden_klas = apps.get_model('Spelden', 'SpeldVoorwaarden')
    boog_klas = apps.get_model('BasisTypen', 'BoogType')
    lkl_klas = apps.get_model('BasisTypen', 'Leeftijdsklasse')

    boog_r = boog_klas.objects.get(afkorting='R')
    boog_c = boog_klas.objects.get(afkorting='C')
    boog_bb = boog_klas.objects.get(afkorting='BB')

    spelden = dict()
    for speld in speld_klas.objects.filter(volgorde__in=(2010, 2011, 2012, 2013, 2014)):
        spelden[speld.volgorde] = speld
    # for

    lkl_dames = lkl_klas.objects.get(volgorde=41, organisatie=ORGANISATIE_WA)       # senioren dames
    lkl_heren = lkl_klas.objects.get(volgorde=42, organisatie=ORGANISATIE_WA)       # senioren heren

    soort = 'Arrowhead'
    bulk = [
        # Recurve heren
        voorwaarden_klas(
            speld=spelden[2010],        # Groen
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=219),
        voorwaarden_klas(
            speld=spelden[2011],        # Grijs
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=275),
        voorwaarden_klas(
            speld=spelden[2012],        # Wit
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=309),
        voorwaarden_klas(
            speld=spelden[2013],        # Zwart
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=333),
        voorwaarden_klas(
            speld=spelden[2014],        # Goud
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=351),

        # Recurve dames
        voorwaarden_klas(
            speld=spelden[2010],        # Groen
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=196),
        voorwaarden_klas(
            speld=spelden[2011],        # Grijs
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=257),
        voorwaarden_klas(
            speld=spelden[2012],        # Wit
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=293),
        voorwaarden_klas(
            speld=spelden[2013],        # Zwart
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=320),
        voorwaarden_klas(
            speld=spelden[2014],        # Goud
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_r,
            aantal_doelen=24,
            benodigde_score=340),

        # Compound heren
        voorwaarden_klas(
            speld=spelden[2010],        # Groen
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=292),
        voorwaarden_klas(
            speld=spelden[2011],        # Grijs
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=340),
        voorwaarden_klas(
            speld=spelden[2012],        # Wit
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=367),
        voorwaarden_klas(
            speld=spelden[2013],        # Zwart
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=387),
        voorwaarden_klas(
            speld=spelden[2014],        # Goud
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=401),

        # Compound dames
        voorwaarden_klas(
            speld=spelden[2010],        # Groen
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=275),
        voorwaarden_klas(
            speld=spelden[2011],        # Grijs
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=325),
        voorwaarden_klas(
            speld=spelden[2012],        # Wit
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=352),
        voorwaarden_klas(
            speld=spelden[2013],        # Zwart
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=373),
        voorwaarden_klas(
            speld=spelden[2014],        # Goud
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_c,
            aantal_doelen=24,
            benodigde_score=389),

        # Barebow heren
        voorwaarden_klas(
            speld=spelden[2010],        # Groen
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=191),
        voorwaarden_klas(
            speld=spelden[2011],        # Grijs
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=250),
        voorwaarden_klas(
            speld=spelden[2012],        # Wit
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=287),
        voorwaarden_klas(
            speld=spelden[2013],        # Zwart
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=315),
        voorwaarden_klas(
            speld=spelden[2014],        # Goud
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_heren,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=336),

        # Barebow dames
        voorwaarden_klas(
            speld=spelden[2010],        # Groen
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=182),
        voorwaarden_klas(
            speld=spelden[2011],        # Grijs
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=238),
        voorwaarden_klas(
            speld=spelden[2012],        # Wit
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=272),
        voorwaarden_klas(
            speld=spelden[2013],        # Zwart
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=295),
        voorwaarden_klas(
            speld=spelden[2014],        # Goud
            discipline=SPELD_DISCIPLINE_VELD,
            wedstrijd_soort=soort,
            leeftijdsklasse=lkl_dames,
            boog_type=boog_bb,
            aantal_doelen=24,
            benodigde_score=313),
    ]
    voorwaarden_klas.objects.bulk_create(bulk)

    # maak nu de 48-doelen scores: dit is (in 2024) het dubbele van de 24-doelen scores
    bulk = list()
    for obj in voorwaarden_klas.objects.filter(speld__volgorde__in=(2010, 2011, 2012, 2013, 2014)):
        obj.pk = None
        obj.aantal_doelen *= 2
        obj.benodigde_score *= 2
        obj.wedstrijd_soort = 'Dubbele arrowhead'
        bulk.append(obj)
    # for
    voorwaarden_klas.objects.bulk_create(bulk)


def maak_voorwaarden_nl_tussenspelden(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    voorwaarden_klas = apps.get_model('Spelden', 'SpeldVoorwaarden')

    spelden = dict()
    for speld in speld_klas.objects.filter(volgorde__in=(4001, 4002, 4003, 4004)):
        spelden[speld.volgorde] = speld
    # for

    soort = "1440-ronde"    # was: 'RK Outdoor'
    bulk = [
        voorwaarden_klas(
            speld=spelden[4001],        # tussenspeld wit
            discipline=SPELD_DISCIPLINE_OUTDOOR,
            wedstrijd_soort=soort,
            benodigde_score=950),
        voorwaarden_klas(
            speld=spelden[4002],        # tussenspeld grijs
            discipline=SPELD_DISCIPLINE_OUTDOOR,
            wedstrijd_soort=soort,
            benodigde_score=1050),
        voorwaarden_klas(
            speld=spelden[4003],        # tussenspeld zwart
            discipline=SPELD_DISCIPLINE_OUTDOOR,
            wedstrijd_soort=soort,
            benodigde_score=1150),
        voorwaarden_klas(
            speld=spelden[4004],        # tussenspeld blauw
            discipline=SPELD_DISCIPLINE_OUTDOOR,
            wedstrijd_soort=soort,
            benodigde_score=1250),
    ]

    voorwaarden_klas.objects.bulk_create(bulk)


def maak_voorwaarden_nl_graadspelden(apps, _):
    # haal de klassen op die van toepassing zijn op het moment van migratie
    speld_klas = apps.get_model('Spelden', 'Speld')
    voorwaarden_klas = apps.get_model('Spelden', 'SpeldVoorwaarden')
    lkl_klas = apps.get_model('BasisTypen', 'Leeftijdsklasse')

    spelden = dict()
    for speld in speld_klas.objects.filter(volgorde__in=(5001, 5002, 5003,
                                                         5101, 5102, 5103,
                                                         5201, 5202, 5203,
                                                         5301, 5302, 5303)):
        spelden[speld.volgorde] = speld
    # for

    lkl_dames = lkl_klas.objects.get(volgorde=41, organisatie=ORGANISATIE_WA)       # senioren dames
    lkl_heren = lkl_klas.objects.get(volgorde=42, organisatie=ORGANISATIE_WA)       # senioren heren

    soort_indoor = 'Indoor'
    soort_outdoor = 'Outdoor'
    soort_veld = 'Veld'
    soort_short_metric = 'Short Metric'

    afstanden_indoor = "18"
    afstanden_outdoor = "90, 70, 50, 30"
    afstanden_short_metric = "50, 30"

    aantal_pijlen_indoor = 2*30
    aantal_pijlen_outdoor = 4*36
    aantal_pijlen_short_metric = 2*36

    bulk = [
        # graadspelden Indoor, heren
        voorwaarden_klas(
            speld=spelden[5001],        # Indoor, 1e graad
            afstanden=afstanden_indoor,
            aantal_pijlen=aantal_pijlen_indoor,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_indoor,
            benodigde_score=460),
        voorwaarden_klas(
            speld=spelden[5002],        # Indoor, 2e graad
            afstanden=afstanden_indoor,
            aantal_pijlen=aantal_pijlen_indoor,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_indoor,
            benodigde_score=520),
        voorwaarden_klas(
            speld=spelden[5003],        # Indoor, 3e graad
            afstanden=afstanden_indoor,
            aantal_pijlen=aantal_pijlen_indoor,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_indoor,
            benodigde_score=560),

        # graadspelden Indoor, dames
        voorwaarden_klas(
            speld=spelden[5001],        # Indoor, 1e graad
            afstanden=afstanden_indoor,
            aantal_pijlen=aantal_pijlen_indoor,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_indoor,
            benodigde_score=450),
        voorwaarden_klas(
            speld=spelden[5002],        # Indoor, 2e graad
            afstanden=afstanden_indoor,
            aantal_pijlen=aantal_pijlen_indoor,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_indoor,
            benodigde_score=510),
        voorwaarden_klas(
            speld=spelden[5003],        # Indoor, 3e graad
            afstanden=afstanden_indoor,
            aantal_pijlen=aantal_pijlen_indoor,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_indoor,
            benodigde_score=550),

        # graadspelden Outdoor, heren
        voorwaarden_klas(
            speld=spelden[5101],        # Outdoor, 1e graad
            afstanden=afstanden_outdoor,
            aantal_pijlen=aantal_pijlen_outdoor,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_outdoor,
            benodigde_score=1025),
        voorwaarden_klas(
            speld=spelden[5102],        # Outdoor, 2e graad
            afstanden=afstanden_outdoor,
            aantal_pijlen=aantal_pijlen_outdoor,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_outdoor,
            benodigde_score=1150),
        voorwaarden_klas(
            speld=spelden[5103],        # Outdoor, 3e graad
            afstanden=afstanden_outdoor,
            aantal_pijlen=aantal_pijlen_outdoor,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_outdoor,
            benodigde_score=1250),

        # graadspelden Outdoor, dames
        voorwaarden_klas(
            speld=spelden[5101],        # Outdoor, 1e graad
            afstanden=afstanden_outdoor,
            aantal_pijlen=aantal_pijlen_outdoor,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_outdoor,
            benodigde_score=1000),
        voorwaarden_klas(
            speld=spelden[5102],        # Outdoor, 2e graad
            afstanden=afstanden_outdoor,
            aantal_pijlen=aantal_pijlen_outdoor,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_outdoor,
            benodigde_score=1125),
        voorwaarden_klas(
            speld=spelden[5103],        # Outdoor, 3e graad
            afstanden=afstanden_outdoor,
            aantal_pijlen=aantal_pijlen_outdoor,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_outdoor,
            benodigde_score=1225),

        # graadspelden Veld, heren
        voorwaarden_klas(
            speld=spelden[5201],        # Veld, 1e graad
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_veld,
            benodigde_score=220,
            aantal_doelen=24),
        voorwaarden_klas(
            speld=spelden[5202],        # Veld, 2e graad
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_veld,
            benodigde_score=270,
            aantal_doelen=24),
        voorwaarden_klas(
            speld=spelden[5203],        # Veld, 3e graad
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_veld,
            benodigde_score=300,
            aantal_doelen=24),

        # graadspelden Veld, dames
        voorwaarden_klas(
            speld=spelden[5201],        # Veld, 1e graad
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_veld,
            benodigde_score=180,
            aantal_doelen=24),
        voorwaarden_klas(
            speld=spelden[5202],        # Veld, 2e graad
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_veld,
            benodigde_score=230,
            aantal_doelen=24),
        voorwaarden_klas(
            speld=spelden[5203],        # Veld, 3e graad
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_veld,
            benodigde_score=260,
            aantal_doelen=24),

        # graadspelden Short Metric, heren
        voorwaarden_klas(
            speld=spelden[5301],        # Short Metric, 1e graad
            afstanden=afstanden_short_metric,
            aantal_pijlen=aantal_pijlen_short_metric,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_short_metric,
            benodigde_score=510),
        voorwaarden_klas(
            speld=spelden[5302],        # Short Metric, 2e graad
            afstanden=afstanden_short_metric,
            aantal_pijlen=aantal_pijlen_short_metric,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_short_metric,
            benodigde_score=585),
        voorwaarden_klas(
            speld=spelden[5303],        # Short Metric, 3e graad
            afstanden=afstanden_short_metric,
            aantal_pijlen=aantal_pijlen_short_metric,
            leeftijdsklasse=lkl_heren,
            wedstrijd_soort=soort_short_metric,
            benodigde_score=635),

        # graadspelden Short Metric, dames
        voorwaarden_klas(
            speld=spelden[5301],        # Short Metric, 1e graad
            afstanden=afstanden_short_metric,
            aantal_pijlen=aantal_pijlen_short_metric,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_short_metric,
            benodigde_score=500),
        voorwaarden_klas(
            speld=spelden[5302],        # Short Metric, 2e graad
            afstanden=afstanden_short_metric,
            aantal_pijlen=aantal_pijlen_short_metric,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_short_metric,
            benodigde_score=560),
        voorwaarden_klas(
            speld=spelden[5303],        # Short Metric, 3e graad
            afstanden=afstanden_short_metric,
            aantal_pijlen=aantal_pijlen_short_metric,
            leeftijdsklasse=lkl_dames,
            wedstrijd_soort=soort_short_metric,
            benodigde_score=610),
    ]
    voorwaarden_klas.objects.bulk_create(bulk)


class Migration(migrations.Migration):

    """ Migratie class voor dit deel van de applicatie """

    replaces = [('Spelden', 'm0006_squashed'),
                ('Spelden', 'm0007_nieuwe_spelden'),
                ('Spelden', 'm0008_aanvraagprep'),
                ('Spelden', 'm0009_aanvraag_fixes'),
                ('Spelden', 'm0010_aanvraagprep_wedstrijd'),
                ('Spelden', 'm0011_bestelling'),
                ('Spelden', 'm0012_short_metric'),
                ('Spelden', 'm0013_graadspelden'),
                ('Spelden', 'm0014_correcties')]

    # dit is de eerste
    initial = True

    # volgorde afdwingen
    dependencies = [
        ('Account', 'm0034_squashed'),
        ('BasisTypen', 'm0064_squashed'),
        ('Bestelling', 'm0014_rename'),
        ('Sporter', 'm0037_squashed'),
        ('Wedstrijden', 'm0068_squashed'),
    ]

    # migratie functies
    operations = [
        migrations.CreateModel(
            name='SpeldAanvraag',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('aangemaakt_op', models.DateField(auto_now_add=True)),
                ('datum_wedstrijd', models.DateField()),
                ('discipline', models.CharField(choices=[('OD', 'Outdoor'), ('IN', 'Indoor'), ('VE', 'Veld'),
                                                         ('XX', 'n.v.t.')], default='XX', max_length=2)),
                ('voor_sporter', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Sporter.sporter')),
                ('wedstrijd', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.SET_NULL, to='Wedstrijden.wedstrijd')),
                ('informatie_wedstrijd', models.CharField(blank=True, default='', max_length=128)),
                ('score', models.PositiveSmallIntegerField(default=0)),
                ('wedstrijd_geslacht', models.CharField(choices=[('M', 'Man'), ('V', 'Vrouw')], default='M', max_length=1)),
                ('boog', models.CharField(choices=[('R', 'Recurve'), ('C', 'Compound'), ('BB', 'Barebow')], default='R', max_length=2)),
                ('score_sm', models.PositiveSmallIntegerField(default=0)),
            ],
            options={
                'verbose_name': 'Speld aanvraag',
                'verbose_name_plural': 'Speld aanvragen',
            },
        ),
        migrations.CreateModel(
            name='Speld',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('volgorde', models.PositiveSmallIntegerField()),
                ('beschrijving', models.CharField(max_length=40)),
                ('categorie', models.CharField(choices=[('Wsr', 'WA ster recurve'),
                                                        ('Wzsr', 'WA zilveren ster recurve'),
                                                        ('Wsc', 'WA ster compound'),
                                                        ('Wzsc', 'WA zilveren ster compound'),
                                                        ('Wt', 'WA target award'),
                                                        ('Wtz', 'WA zilveren target award'),
                                                        ('Wa', 'WA arrowhead speld'),
                                                        ('Wa24', 'WA arrowhead 2024 speld'),
                                                        ('Waba', 'WA beginner award'),
                                                        ('Ngi', 'NL graadspeld indoor'),
                                                        ('Ngo', 'NL graadspeld outdoor'),
                                                        ('Ngv', 'NL graadspeld veld'),
                                                        ('Ngs', 'NL graadspeld short metric'),
                                                        ('Nga', 'NL graadspeld algemeen'),
                                                        ('Nt', 'NL tussenspeld')], max_length=4)),
                ('boog_type', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                to='BasisTypen.boogtype')),
                ('pas_code', models.CharField(blank=True, default='', max_length=10)),
            ],
            options={
                'verbose_name': 'Speld',
                'verbose_name_plural': 'Spelden',
            },
        ),
        migrations.CreateModel(
            name='SpeldVoorwaarden',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('discipline', models.CharField(choices=[('OD', 'Outdoor'), ('IN', 'Indoor'), ('VE', 'Veld'),
                                                         ('XX', 'n.v.t.')], default='XX', max_length=2)),
                ('wedstrijd_soort', models.CharField(max_length=20)),
                ('benodigde_score', models.PositiveSmallIntegerField()),
                ('afstanden', models.CharField(blank=True, default='', max_length=20)),
                ('aantal_doelen', models.PositiveSmallIntegerField(default=0)),
                ('aantal_pijlen', models.PositiveSmallIntegerField(default=0)),
                ('boog_type', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                to='BasisTypen.boogtype')),
                ('leeftijdsklasse', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.PROTECT,
                                                      to='BasisTypen.leeftijdsklasse')),
                ('speld', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Spelden.speld')),
            ],
            options={
                'verbose_name': 'Speld voorwaarden',
                'verbose_name_plural': 'Speld voorwaarden',
            },
        ),
        migrations.CreateModel(
            name='SpeldToegekend',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('datum', models.DateField()),
                ('speld', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Spelden.speld')),
                ('sporter', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Sporter.sporter')),
            ],
            options={
                'verbose_name': 'Speld toegekend',
                'verbose_name_plural': 'Speld toegekend',
            },
        ),
        migrations.CreateModel(
            name='SpeldBestelling',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('aangemaakt_op', models.DateField(auto_now_add=True)),
                ('is_nieuwe_aanvraag', models.BooleanField(default=True)),
                ('status', models.CharField(choices=[('M', 'Reservering'), ('B', 'Besteld'), ('BO', 'Betaald'),
                                                     ('A', 'Geannuleerd')],
                                            default='M', max_length=2)),
                ('aanvraag', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                               to='Spelden.speldaanvraag')),
                ('bestelling_regel', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.CASCADE,
                                                       to='Bestelling.bestellingregel')),
                ('door_account', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.SET_NULL,
                                                   to='Account.account')),
                ('speld', models.ForeignKey(on_delete=models.deletion.PROTECT, to='Spelden.speld')),
                ('log', models.TextField(blank=True)),
            ],
            options={
                'verbose_name': 'Speld bestelling',
                'verbose_name_plural': 'Speld bestellingen',
            },
        ),
        migrations.CreateModel(
            name='SpeldAanvraagPrep',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('aangemaakt_op', models.DateField(auto_now_add=True)),
                ('heeft_data_stap1', models.BooleanField(default=False)),
                ('heeft_data_stap2', models.BooleanField(default=False)),
                ('heeft_data_stap3', models.BooleanField(default=False)),
                ('discipline', models.CharField(choices=[('OD', 'Outdoor'), ('IN', 'Indoor'), ('VE', 'Veld'),
                                                         ('XX', 'n.v.t.')],
                                                default='XX', max_length=2)),
                ('boog', models.CharField(choices=[('R', 'Recurve'), ('C', 'Compound'), ('BB', 'Barebow')],
                                          default='R', max_length=2)),
                ('score', models.PositiveSmallIntegerField(default=0)),
                ('afstanden', models.CharField(default='', max_length=15)),
                ('aantal_pijlen', models.PositiveSmallIntegerField(default=0)),
                ('aantal_doelen', models.PositiveSmallIntegerField(default=0)),
                ('voor_sporter', models.ForeignKey(on_delete=models.deletion.CASCADE, to='Sporter.sporter')),
                ('wedstrijd_geslacht', models.CharField(choices=[('M', 'Man'), ('V', 'Vrouw')],
                                                        default='M', max_length=1)),
                ('datum_wedstrijd', models.DateField(default='2000-01-01')),
                ('informatie_wedstrijd', models.CharField(blank=True, default='', max_length=128)),
                ('wedstrijd', models.ForeignKey(blank=True, null=True, on_delete=models.deletion.SET_NULL,
                                                to='Wedstrijden.wedstrijd')),
                ('score_sm', models.PositiveSmallIntegerField(default=0)),
            ],
            options={
                'verbose_name': 'Speld aanvraag prep',
                'verbose_name_plural': 'Speld aanvraag prep',
            },
        ),
        migrations.RunPython(maak_spelden_wa_ster, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_spelden_wa_arrowhead, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_spelden_wa_target_awards, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_spelden_wa_beginner_awards, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_spelden_nl_graadspelden, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_spelden_nl_tussenspelden, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_voorwaarden_wa_ster_recurve, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_voorwaarden_wa_ster_compound, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_voorwaarden_wa_target_awards, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_voorwaarden_wa_arrowhead, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_voorwaarden_nl_tussenspelden, reverse_code=migrations.RunPython.noop),
        migrations.RunPython(maak_voorwaarden_nl_graadspelden, reverse_code=migrations.RunPython.noop),
    ]

# end of file
