#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "WildGameMode.generated.h"

UCLASS()
class PROJECTWILD_API AWildGameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AWildGameMode();
    virtual void StartPlay() override;
};
