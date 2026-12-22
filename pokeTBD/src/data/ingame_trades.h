static const struct InGameTrade sInGameTrades[] = {
    [INGAME_TRADE_MR_MIME] = 
    {
        .nickname = _("MIMIEN"),
        .species = SPECIES_MR_MIME,
        .ivs = {20, 15, 17, 24, 23, 22},
        .abilityNum = 0,
        .otId = 1985,
        .conditions = {5, 5, 5, 30, 5},
        .personality = 0x00009cae,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("REYLEY"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_ABRA
    }, 
    [INGAME_TRADE_JYNX] = 
    {
        .nickname = _("ZYNX"),
        .species = SPECIES_JYNX,
        .ivs = {18, 17, 18, 22, 25, 21},
        .abilityNum = 0,
        .otId = 36728,
        .conditions = {5, 30, 5, 5, 5},
        .personality = 0x498a2e1d,
        .heldItem = ITEM_FAB_MAIL,
        .mailNum = 0,
        .otName = _("DONTAE"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_POLIWHIRL
    }, 
    [INGAME_TRADE_NIDORAN] = 
    {
#if defined(FIRERED)
        .nickname = _("MS. NIDO"),
        .species = SPECIES_NIDORAN_F,
        .ivs = {22, 18, 25, 19, 15, 22},
        .abilityNum = 0,
        .otId = 63184,
        .conditions = {5, 5, 5, 5, 30},
        .personality = 0x4c970b89,
        .heldItem = ITEM_TINY_MUSHROOM,
        .mailNum = 255,
        .otName = _("SAIGE"),
        .otGender = FEMALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_NIDORAN_M
#elif defined(LEAFGREEN)
        .nickname = _("MR. NIDO"),
        .species = SPECIES_NIDORAN_M,
        .ivs = {19, 25, 18, 22, 22, 15},
        .abilityNum = 0,
        .otId = 63184,
        .conditions = {30, 5, 5, 5, 5},
        .personality = 0x4c970b9e,
        .heldItem = ITEM_TINY_MUSHROOM,
        .mailNum = 255,
        .otName = _("SAIGE"),
        .otGender = FEMALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_NIDORAN_F
#endif
    }, 
    [INGAME_TRADE_FARFETCHD] = 
    {
        .nickname = _("CH'DING"),
        .species = SPECIES_FARFETCHD,
        .ivs = {20, 25, 21, 24, 15, 20},
        .abilityNum = 0,
        .otId = 8810,
        .conditions = {30, 5, 5, 5, 5},
        .personality = 0x151943d7,
        .heldItem = ITEM_STICK,
        .mailNum = 255,
        .otName = _("ELYSSA"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_SPEAROW
    }, 
    [INGAME_TRADE_NIDORINOA] = 
    {
#if defined(FIRERED)
        .nickname = _("NINA"),
        .species = SPECIES_NIDORINA,
        .ivs = {22, 25, 18, 19, 22, 15},
        .abilityNum = 0,
        .otId = 13637,
        .conditions = {5, 5, 30, 5, 5},
        .personality = 0x00eeca15,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("TURNER"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_NIDORINO
#elif defined(LEAFGREEN)
        .nickname = _("NINO"),
        .species = SPECIES_NIDORINO,
        .ivs = {19, 18, 25, 22, 15, 22},
        .abilityNum = 0,
        .otId = 13637,
        .conditions = {5, 5, 5, 5, 30},
        .personality = 0x00eeca19,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("TURNER"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_NIDORINA
#endif
    }, 
    [INGAME_TRADE_LICKITUNG] = 
    {
        .nickname = _("MARC"),
        .species = SPECIES_LICKITUNG,
        .ivs = {24, 19, 21, 15, 23, 21},
        .abilityNum = 0,
        .otId = 1239,
        .conditions = {5, 5, 5, 5, 30},
        .personality = 0x451308ab,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("HADEN"),
        .otGender = MALE,
        .sheen = 10,
#if defined(FIRERED)
        .requestedSpecies = SPECIES_GOLDUCK
#elif defined(LEAFGREEN)
        .requestedSpecies = SPECIES_SLOWBRO
#endif
    }, 
    [INGAME_TRADE_ELECTRODE] = 
    {
        .nickname = _("ESPHERE"),
        .species = SPECIES_ELECTRODE,
        .ivs = {19, 16, 18, 25, 25, 19},
        .abilityNum = 1,
        .otId = 50298,
        .conditions = {30, 5, 5, 5, 5},
        .personality = 0x06341016,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("CLIFTON"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_RAICHU
    }, 
    [INGAME_TRADE_TANGELA] = 
    {
        .nickname = _("TANGENY"),
        .species = SPECIES_TANGELA,
        .ivs = {22, 17, 25, 16, 23, 20},
        .abilityNum = 0,
        .otId = 60042,
        .conditions = {5, 5, 30, 5, 5},
        .personality = 0x5c77ecfa,
        .heldItem = ITEM_STARDUST,
        .mailNum = 255,
        .otName = _("NORMA"),
        .otGender = FEMALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_VENONAT
    },
    [INGAME_TRADE_SEEL] = 
    {
        .nickname = _("SEELOR"),
        .species = SPECIES_SEEL,
        .ivs = {24, 15, 22, 16, 23, 22},
        .abilityNum = 0,
        .otId = 9853,
        .conditions = {5, 5, 5, 5, 30},
        .personality = 0x482cac89,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("GARETT"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_PONYTA
    },
    // Kyle's TRUNKS, a PHANPY (the project owner's choice; Crystal's is the
    // ONIX ROCKY). Crystal's Bitter Berry is a Persim Berry in Gen 3; IVs
    // follow Crystal's DVs (attack 9, defense 6, speed 6, special 6) doubled.
    [INGAME_TRADE_PHANPY] =
    {
        .nickname = _("TRUNKS"),
        .species = SPECIES_PHANPY,
        .ivs = {12, 18, 12, 12, 12, 12},
        .abilityNum = 0,
        .otId = 48926,
        .conditions = {5, 30, 5, 5, 5},
        .personality = 0x9b3e7a12,
        .heldItem = ITEM_PERSIM_BERRY,
        .mailNum = 255,
        .otName = _("KYLE"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_BELLSPROUT
    },
    // Tim's VOLTY, an ELEKID (Crystal's is a VOLTORB: trades give Gen 2 or 3
    // POKéMON, the project owner's rule). Crystal's PRZCUREBERRY is a Cheri Berry in
    // Gen 3; IVs follow Crystal's DVs (attack 9, defense 8, speed 8,
    // special 8; HP 8) doubled.
    [INGAME_TRADE_ELEKID] =
    {
        .nickname = _("VOLTY"),
        .species = SPECIES_ELEKID,
        .ivs = {16, 18, 16, 16, 16, 16},
        .abilityNum = 0,
        .otId = 29189,
        .conditions = {5, 5, 5, 30, 5},
        .personality = 0x5c21e804,
        .heldItem = ITEM_CHERI_BERRY,
        .mailNum = 255,
        .otName = _("TIM"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_KRABBY
    },
    // Emy's DORIS, a BAGON (the project owner's choice; Crystal's is a DODRIO), female, holding a SMOKE BALL.
    [INGAME_TRADE_BAGON] =
    {
        .nickname = _("DORIS"),
        .species = SPECIES_BAGON,
        .ivs = {14, 14, 12, 12, 12, 12},
        .abilityNum = 0,
        .otId = 283,
        .conditions = {5, 5, 30, 5, 5},
        .personality = 0x2a1c0f10,
        .heldItem = ITEM_SMOKE_BALL,
        .mailNum = 255,
        .otName = _("EMY"),
        .otGender = FEMALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_DRATINI
    },
    // The Cianwood photographer's CHINCHOU, FLASH (the project owner's choice; not in Crystal).
    [INGAME_TRADE_CHINCHOU] =
    {
        .nickname = _("FLASH"),
        .species = SPECIES_CHINCHOU,
        .ivs = {16, 12, 12, 16, 18, 16},
        .abilityNum = 0,
        .otId = 35135,
        .conditions = {5, 30, 5, 5, 5},
        .personality = 0x41d7b6c8,
        .heldItem = ITEM_NONE,
        .mailNum = 255,
        .otName = _("ANSEL"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_TENTACOOL
    },
    // Mike's MUSCLE, a MAKUHITA for an ABRA (Crystal's is a MACHOP). Crystal's
    // GOLD BERRY is a Sitrus Berry in Gen 3; IVs follow Crystal's DVs
    // (attack 3, defense 7, speed 6, special 6) doubled.
    [INGAME_TRADE_MAKUHITA] =
    {
        .nickname = _("MUSCLE"),
        .species = SPECIES_MAKUHITA,
        .ivs = {12, 6, 14, 12, 12, 12},
        .abilityNum = 1,
        .otId = 37460,
        .conditions = {30, 5, 5, 5, 5},
        .personality = 0x6e0a3b52,
        .heldItem = ITEM_SITRUS_BERRY,
        .mailNum = 255,
        .otName = _("MIKE"),
        .otGender = MALE,
        .sheen = 10,
        .requestedSpecies = SPECIES_ABRA
    }
};

static const u16 sInGameTradeMailMessages[][10] = {
    {
        EC_WORD_THAT_S,
        EC_WORD_A,
        EC_WORD_HEALTHY,
        EC_POKEMON(JYNX),
        EC_WORD_EXCL,
        EC_WORD_BE,
        EC_WORD_KIND,
        EC_WORD_TO,
        EC_WORD_IT
    }
};
