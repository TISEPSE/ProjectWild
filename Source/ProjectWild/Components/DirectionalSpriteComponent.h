#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "DirectionalSpriteComponent.generated.h"

class UPaperFlipbook;
class UPaperFlipbookComponent;

UCLASS(ClassGroup=(Paper2D), meta=(BlueprintSpawnableComponent))
class PROJECTWILD_API UDirectionalSpriteComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    UDirectionalSpriteComponent();

    static int32 SelectView(double Angle, int32 Previous, float Margin);
    void UpdateView(const FVector& CameraLocation);

    UPROPERTY(EditAnywhere, Category="Directions", meta=(ClampMin="0", ClampMax="10", Units="deg"))
    float Hysteresis = 3.f;

    UPROPERTY(EditAnywhere, Category="Directions")
    TArray<TObjectPtr<UPaperFlipbook>> IdleViews;

    UPROPERTY(EditAnywhere, Category="Directions")
    TArray<TObjectPtr<UPaperFlipbook>> WalkViews;

    UPROPERTY(BlueprintReadWrite, Category="Directions")
    bool bWalking = false;

    UPROPERTY(BlueprintReadOnly, Transient, Category="Directions")
    int32 CurrentView = INDEX_NONE;

protected:
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction) override;

private:
    UPROPERTY(Transient)
    TObjectPtr<UPaperFlipbookComponent> Sprite;

    bool bPlayingWalk = false;
};
