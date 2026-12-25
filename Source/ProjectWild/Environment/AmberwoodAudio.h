#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "AmberwoodAudio.generated.h"

class USoundWave;
class UAudioComponent;

struct FTrailStride
{
    bool Advance(double Distance, double Speed, bool bGrounded, bool bCrouched);
    static bool IsTrail(const FVector& Position);
    double Phase = 0.6;
};

UCLASS()
class PROJECTWILD_API AAmberwoodAudio : public AActor
{
    GENERATED_BODY()

public:
    AAmberwoodAudio();
    virtual void Tick(float DeltaSeconds) override;

    UPROPERTY(EditInstanceOnly, Category="Audio")
    TObjectPtr<USoundWave> Forest;

    UPROPERTY(EditInstanceOnly, Category="Audio")
    TArray<TObjectPtr<USoundWave>> Gravel;

    UPROPERTY(EditInstanceOnly, Category="Audio")
    TArray<TObjectPtr<USoundWave>> Grass;

protected:
    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
    UPROPERTY(Transient)
    TObjectPtr<UAudioComponent> Ambience;

    TWeakObjectPtr<ACharacter> Listener;
    FVector LastPosition = FVector::ZeroVector;
    FTrailStride Stride;
    FRandomStream Random;
    int32 LastGravel = INDEX_NONE;
    int32 LastGrass = INDEX_NONE;
};
