#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "WildGoblin.generated.h"

UENUM(BlueprintType)
enum class EGoblinPhase : uint8
{
    Idle, Chase, Windup, Strike, Recovery
};

UCLASS()
class PROJECTWILD_API AWildGoblin : public ACharacter
{
    GENERATED_BODY()

public:
    AWildGoblin();
    virtual void Tick(float DeltaSeconds) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    UPROPERTY(BlueprintReadOnly, Replicated, Category="Encounter")
    EGoblinPhase Phase = EGoblinPhase::Idle;

    DECLARE_EVENT_OneParam(AWildGoblin, FStrike, APawn*)
    FStrike OnStrike;

private:
    UPROPERTY(EditDefaultsOnly, Category="Encounter", meta=(ClampMin="0"))
    float StrikeDamage = 20.f;

    UPROPERTY()
    TObjectPtr<class UStaticMeshComponent> Visual;

    UPROPERTY()
    TObjectPtr<class UMaterialInstanceDynamic> Ink;

    TWeakObjectPtr<APawn> Target;
    float Remaining = 0;
    float SearchDelay = 0;
    float WalkTime = 0;
    int32 View = INDEX_NONE;
    int32 Frame = INDEX_NONE;

    void Think(float DeltaSeconds);
    bool CanSee(const APawn* Pawn, float Range) const;
    void Animate(float DeltaSeconds);
};
