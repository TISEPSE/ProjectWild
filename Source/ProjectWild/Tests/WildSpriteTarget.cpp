#include "WildSpriteTarget.h"
#include "../Components/DirectionalSpriteComponent.h"
#include "Components/CapsuleComponent.h"
#include "PaperFlipbookComponent.h"
#include "PaperSpriteComponent.h"

AWildSpriteTarget::AWildSpriteTarget()
{
    PrimaryActorTick.bCanEverTick = true;
    auto* Capsule = CreateDefaultSubobject<UCapsuleComponent>(TEXT("Body"));
    Capsule->InitCapsuleSize(37.f, 72.f);
    Capsule->SetCollisionProfileName(TEXT("Pawn"));
    SetRootComponent(Capsule);
    Visual = CreateDefaultSubobject<UPaperFlipbookComponent>(TEXT("Visual"));
    Visual->SetupAttachment(Capsule);
    Visual->SetRelativeLocation(FVector(0, 0, -72));
    Visual->SetRelativeRotation(FRotator(0, -90, 0));
    Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    ContactShadow = CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("ContactShadow"));
    ContactShadow->SetupAttachment(Capsule);
    ContactShadow->SetRelativeLocation(FVector(0, 0, -72.15));
    ContactShadow->SetRelativeRotation(FRotator(0, 90, 90));
    ContactShadow->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    ContactShadow->SetCastShadow(false);
    Directions = CreateDefaultSubobject<UDirectionalSpriteComponent>(TEXT("Directions"));
}

void AWildSpriteTarget::BeginPlay()
{
    Super::BeginPlay();
    Origin = GetActorLocation();
    Heading = GetActorForwardVector();
    Directions->bWalking = TravelDistance > 0.f;
    SetActorTickEnabled(Directions->bWalking);
}

void AWildSpriteTarget::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (TravelDistance <= 0.f)
    {
        return;
    }
    Distance = FMath::Fmod(Distance + 110.f * DeltaSeconds, 2.f * TravelDistance);
    const bool bReturning = Distance >= TravelDistance;
    const float Position = bReturning ? 2.f * TravelDistance - Distance : Distance;
    SetActorLocationAndRotation(Origin + Heading * Position, (bReturning ? -Heading : Heading).Rotation());
}
