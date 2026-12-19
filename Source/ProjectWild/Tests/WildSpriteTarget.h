#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WildSpriteTarget.generated.h"

UCLASS()
class PROJECTWILD_API AWildSpriteTarget : public AActor
{
    GENERATED_BODY()

public:
    AWildSpriteTarget();
    static constexpr float TravelSpeed = 110.f;

    UPROPERTY(VisibleAnywhere, Category="Test")
    TObjectPtr<class UDirectionalSpriteComponent> Directions;

    UPROPERTY(VisibleAnywhere, Category="Test")
    TObjectPtr<class UPaperFlipbookComponent> Visual;

    UPROPERTY(VisibleAnywhere, Category="Test")
    TObjectPtr<class UPaperSpriteComponent> ContactShadow;

    UPROPERTY(EditInstanceOnly, Category="Test", meta=(ClampMin="0", Units="cm"))
    float TravelDistance = 0.f;

protected:
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

private:
    void AlignToFloor();

    FVector Origin;
    FVector Heading;
    float Distance = 0.f;
};
