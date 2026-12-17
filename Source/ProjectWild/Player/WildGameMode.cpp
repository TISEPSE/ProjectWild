#include "WildGameMode.h"
#include "WildCharacter.h"

AWildGameMode::AWildGameMode()
{
    DefaultPawnClass = AWildCharacter::StaticClass();
}
