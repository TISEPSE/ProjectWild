#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "WildHUD.generated.h"

UCLASS()
class PROJECTWILD_API AWildHUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;

private:
    double SampleStart = 0;
    int32 Frames = 0;
    FString Label = TEXT("-- FPS");
};
