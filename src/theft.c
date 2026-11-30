#include "global.h"
#include "event_data.h"
#include "item.h"
#include "money.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "theft.h"
#include "constants/items.h"

// Money the player is left with after the Theft.
#define THEFT_MONEY_LEFT 3000

// The stolen data reuses space the original game left unused. These fail the
// build if it ever grows past that space and shifts the save layout.
STATIC_ASSERT(sizeof(struct SaveBlock2) == 0xF24, StolenGoodsFitsInSaveBlock2);
STATIC_ASSERT(sizeof(struct SaveBlock1) == 0x3D68, StolenBagFitsInSaveBlock1);

void ClearStolenGoods(void)
{
    memset(&gSaveBlock2Ptr->stolen, 0, sizeof(gSaveBlock2Ptr->stolen));
    memset(&gSaveBlock1Ptr->stolenBag, 0, sizeof(gSaveBlock1Ptr->stolenBag));
}

static void TakePocket(struct ItemSlot *dest, struct ItemSlot *pocket, u32 count)
{
    u32 i;

    for (i = 0; i < count; i++)
    {
        dest[i].itemId = pocket[i].itemId;
        dest[i].quantity = (pocket[i].itemId != ITEM_NONE) ? GetBagItemQuantity(&pocket[i].quantity) : 0;
        pocket[i].itemId = ITEM_NONE;
        SetBagItemQuantity(&pocket[i].quantity, 0);
    }
}

// Moves every stored Pokemon to the front of the PC and returns how many
// boxes they fill.
static u8 CompactBoxes(void)
{
    u32 read, write = 0;
    struct BoxPokemon *boxes = &gPokemonStoragePtr->boxes[0][0];

    for (read = 0; read < TOTAL_BOXES_COUNT * IN_BOX_COUNT; read++)
    {
        if (GetBoxMonData(&boxes[read], MON_DATA_SANITY_HAS_SPECIES))
        {
            if (read != write)
            {
                boxes[write] = boxes[read];
                ZeroBoxMonData(&boxes[read]);
            }
            write++;
        }
    }
    return (write + IN_BOX_COUNT - 1) / IN_BOX_COUNT;
}

// The Theft: Team Rocket takes the party, the bag's items (key items stay)
// and most of the player's money, and the pre-Theft PC boxes are sealed.
void TheftTakeEverything(void)
{
    struct StolenGoods *stolen = &gSaveBlock2Ptr->stolen;
    struct StolenBag *bag = &gSaveBlock1Ptr->stolenBag;
    struct ItemSlot *tmHm = gSaveBlock1Ptr->bagPocket_TMHM;
    u32 i, money, left;

    ClearStolenGoods();

    stolen->partyCount = CalculatePlayerPartyCount();
    for (i = 0; i < PARTY_SIZE; i++)
        stolen->party[i] = gPlayerParty[i].box;
    ZeroPlayerPartyMons();
    gPlayerPartyCount = 0;

    TakePocket(bag->items, gSaveBlock1Ptr->bagPocket_Items, BAG_ITEMS_COUNT);
    TakePocket(bag->pokeBalls, gSaveBlock1Ptr->bagPocket_PokeBalls, BAG_POKEBALLS_COUNT);
    TakePocket(bag->berries, gSaveBlock1Ptr->bagPocket_Berries, BAG_BERRIES_COUNT);
    for (i = 0; i < BAG_TMHM_COUNT; i++) // TM quantities never exceed 99
    {
        stolen->tmHmIds[i] = tmHm[i].itemId;
        stolen->tmHmQuantities[i] = (tmHm[i].itemId != ITEM_NONE) ? GetBagItemQuantity(&tmHm[i].quantity) : 0;
        tmHm[i].itemId = ITEM_NONE;
        SetBagItemQuantity(&tmHm[i].quantity, 0);
    }

    money = GetMoney(&gSaveBlock1Ptr->money);
    left = (money < THEFT_MONEY_LEFT) ? money : THEFT_MONEY_LEFT;
    stolen->money = money - left;
    SetMoney(&gSaveBlock1Ptr->money, left);

    stolen->sealedBoxCount = CompactBoxes();
    if (stolen->sealedBoxCount < TOTAL_BOXES_COUNT)
        gPokemonStoragePtr->currentBox = stolen->sealedBoxCount;

    FlagSet(FLAG_LOCKOUT_ACTIVE);
    // No Pokemon until the player receives a Johto starter.
    FlagClear(FLAG_SYS_POKEMON_GET);
    // TODO: replace with per-box sealing so the unsealed boxes stay usable.
    FlagSet(FLAG_SYS_PC_STORAGE_DISABLED);
}
