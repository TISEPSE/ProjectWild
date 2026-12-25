#include "AmberwoodAudio.h"
#include "Components/AudioComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"

bool FTrailStride::IsTrail(const FVector& Position)
{
    const double X = Position.X * 0.01;
    const double Center = 2.8 * FMath::Sin(0.152 * X) - 1.4 * FMath::Sin(0.305 * X);
    const double Width = 1.67 + 0.15 * FMath::Sin(0.86 * X) + 0.13 * FMath::Cos(1.72 * X);
    return FMath::Abs(Position.Y * 0.01 - Center) <= Width;
}

bool FTrailStride::Advance(double Distance, double Speed, bool bGrounded, bool bCrouched)
{
    if (!bGrounded || Speed < 10 || Distance > 125)
    {
        Phase = 0.6;
        return false;
    }
    const double Length = bCrouched ? 145.0 : FMath::GetMappedRangeValueClamped(
        FVector2D(450, 750), FVector2D(200, 230), Speed);
    Phase += Distance / Length;
    if (Phase < 1)
    {
        return false;
    }
    Phase -= 1;
    return true;
}

AAmberwoodAudio::AAmberwoodAudio()
{
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bAllowTickOnDedicatedServer = false;
    PrimaryActorTick.TickGroup = TG_PostPhysics;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}

void AAmberwoodAudio::BeginPlay()
{
    Super::BeginPlay();
    Random.GenerateNewSeed();
    if (Forest && GetNetMode() != NM_DedicatedServer)
    {
        Ambience = UGameplayStatics::CreateSound2D(this, Forest, 0.26f, 1.f, 0.f, nullptr, false, false);
        if (Ambience)
        {
            Ambience->FadeIn(1.5f);
        }
    }
}

void AAmberwoodAudio::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (IsValid(Ambience))
    {
        Ambience->Stop();
        Ambience->DestroyComponent();
    }
    Super::EndPlay(EndPlayReason);
}

void AAmberwoodAudio::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    ACharacter* Player = UGameplayStatics::GetPlayerCharacter(this, 0);
    if (!Player || !Player->IsLocallyControlled())
    {
        Listener.Reset();
        return;
    }
    const FVector Position = Player->GetActorLocation();
    if (Player != Listener.Get())
    {
        Listener = Player;
        LastPosition = Position;
        Stride = FTrailStride();
        return;
    }
    const double Distance = FVector::Dist2D(Position, LastPosition);
    LastPosition = Position;
    const double Speed = Player->GetVelocity().Size2D();
    if (!Stride.Advance(Distance, Speed, Player->GetCharacterMovement()->IsMovingOnGround(), Player->bIsCrouched))
    {
        return;
    }
    const bool bTrail = FTrailStride::IsTrail(Position);
    const auto& Steps = bTrail ? Gravel : Grass;
    if (Steps.IsEmpty())
    {
        return;
    }
    int32& Last = bTrail ? LastGravel : LastGrass;
    Last = Last == INDEX_NONE || Steps.Num() == 1 ? Random.RandRange(0, Steps.Num() - 1)
        : (Last + Random.RandRange(1, Steps.Num() - 1)) % Steps.Num();
    const float Gain = Player->bIsCrouched ? 0.12f : Speed > 550 ? 0.36f : 0.25f;
    UGameplayStatics::PlaySound2D(this, Steps[Last], Gain, Random.FRandRange(0.96f, 1.04f));
}
