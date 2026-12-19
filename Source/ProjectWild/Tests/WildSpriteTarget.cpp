#include "WildSpriteTarget.h"
#include "../Components/DirectionalSpriteComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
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
    AlignToFloor();
}

void AWildSpriteTarget::AlignToFloor()
{
    const FVector Feet = GetActorLocation() - FVector::UpVector * 72;
    const FVector Range = FVector::UpVector * 35;
    const FCollisionQueryParams Params(SCENE_QUERY_STAT(ScoutFloor), false, this);
    FHitResult Hit;
    if (GetWorld()->LineTraceSingleByChannel(Hit, Feet + Range, Feet - Range, ECC_Visibility, Params)
        && Hit.ImpactNormal.Z >= 0.7)
    {
        const FQuat Tilt = FQuat::FindBetweenNormals(FVector::UpVector, Hit.ImpactNormal);
        Visual->SetWorldLocation(Hit.ImpactPoint + FVector::UpVector * 1.5);
        ContactShadow->SetWorldLocationAndRotation(Hit.ImpactPoint + FVector::UpVector * 1.35,
            Tilt * FRotator(0, 90, 90).Quaternion());
        ContactShadow->SetVisibility(true);
    }
    else
    {
        Visual->SetRelativeLocation(FVector(0, 0, -72));
        ContactShadow->SetVisibility(false);
    }
}

void AWildSpriteTarget::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (TravelDistance <= 0.f)
    {
        return;
    }
    Distance = FMath::Fmod(Distance + TravelSpeed * DeltaSeconds, 2.f * TravelDistance);
    const bool bReturning = Distance >= TravelDistance;
    const float Position = bReturning ? 2.f * TravelDistance - Distance : Distance;
    SetActorLocationAndRotation(Origin + Heading * Position, (bReturning ? -Heading : Heading).Rotation());
    AlignToFloor();
}
