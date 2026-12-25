#include "WildGameMode.h"
#include "WildCharacter.h"
#include "WildHUD.h"
#include "../Creatures/WildGoblin.h"

AWildGameMode::AWildGameMode()
{
    DefaultPawnClass = AWildCharacter::StaticClass();
    HUDClass = AWildHUD::StaticClass();
}

void AWildGameMode::StartPlay()
{
    Super::StartPlay();
    UWorld* World = GetWorld();
    if (World->GetMapName().EndsWith(TEXT("L_Amberwood")))
    {
        FHitResult Floor;
        if (World->LineTraceSingleByChannel(Floor, FVector(1300,450,400), FVector(1300,450,-400), ECC_Visibility))
        {
            World->SpawnActor<AWildGoblin>(Floor.ImpactPoint + FVector(0,0,66), FRotator(0,180,0));
        }
    }
}
