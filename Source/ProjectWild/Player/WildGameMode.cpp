#include "WildGameMode.h"
#include "WildCharacter.h"
#include "WildHUD.h"

AWildGameMode::AWildGameMode()
{
    DefaultPawnClass = AWildCharacter::StaticClass();
    HUDClass = AWildHUD::StaticClass();
}
