#include "WildGoblin.h"
#include "../Components/DirectionalSpriteComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Net/UnrealNetwork.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"
#include "UObject/ConstructorHelpers.h"

AWildGoblin::AWildGoblin()
{
    PrimaryActorTick.bCanEverTick = true;
    AutoPossessAI = EAutoPossessAI::Disabled;
    GetCapsuleComponent()->InitCapsuleSize(32, 63);
    GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
    GetCharacterMovement()->bRunPhysicsWithNoController = true;
    GetCharacterMovement()->MaxWalkSpeed = 235;
    Visual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Goblin"));
    Visual->SetupAttachment(GetRootComponent());
    Visual->SetRelativeLocation(FVector(0,0,6));
    Visual->SetRelativeScale3D(FVector(1.48));
    Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Visual->SetCastShadow(false);
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane"));
    static ConstructorHelpers::FObjectFinder<UMaterialInterface> Material(TEXT("/Game/ProjectWild/Art/Sprites/Goblin/M_Goblin"));
    Visual->SetStaticMesh(Plane.Object);
    Visual->SetMaterial(0, Material.Object);
    auto* Shadow = CreateDefaultSubobject<UPaperSpriteComponent>(TEXT("Contact"));
    Shadow->SetupAttachment(GetRootComponent());
    Shadow->SetRelativeLocationAndRotation(FVector(0,0,-62), FRotator(0,90,90));
    Shadow->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    static ConstructorHelpers::FObjectFinder<UPaperSprite> Contact(TEXT("/Game/ProjectWild/Art/Sprites/Scout/SPR_ScoutShadow"));
    Shadow->SetSprite(Contact.Object);
}

void AWildGoblin::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AWildGoblin, Phase);
}

bool AWildGoblin::CanSee(const APawn* Pawn, float Range) const
{
    if (!IsValid(Pawn) || !Pawn->IsPlayerControlled() ||
        FVector::DistSquared(Pawn->GetActorLocation(), GetActorLocation()) > Range * Range)
    {
        return false;
    }
    FCollisionQueryParams Query(SCENE_QUERY_STAT(GoblinSight), false, this);
    Query.AddIgnoredActor(Pawn);
    return !GetWorld()->LineTraceTestByChannel(GetActorLocation() + FVector(0,0,35),
        Pawn->GetActorLocation(), ECC_Visibility, Query);
}

void AWildGoblin::Think(float DeltaSeconds)
{
    Remaining -= DeltaSeconds;
    APawn* Player = Target.Get();
    if (Phase == EGoblinPhase::Windup)
    {
        if (Remaining <= 0)
        {
            Phase = EGoblinPhase::Strike;
            Remaining = 0.18f;
            if (CanSee(Player, 155) && GetActorForwardVector().Dot(
                (Player->GetActorLocation() - GetActorLocation()).GetSafeNormal2D()) >= 0.65)
            {
                UGameplayStatics::ApplyDamage(Player, StrikeDamage, GetController(), this, nullptr);
                OnStrike.Broadcast(Player);
            }
        }
        return;
    }
    if (Phase == EGoblinPhase::Strike)
    {
        if (Remaining <= 0)
        {
            Phase = EGoblinPhase::Recovery;
            Remaining = 0.85f;
        }
        return;
    }
    if (Phase == EGoblinPhase::Recovery && Remaining > 0)
    {
        return;
    }
    SearchDelay -= DeltaSeconds;
    if (SearchDelay <= 0)
    {
        SearchDelay = 0.12f;
        if (!CanSee(Player, 1500))
        {
            Player = nullptr;
            float Range = 900;
            for (auto It = GetWorld()->GetPlayerControllerIterator(); It; ++It)
            {
                APawn* Candidate = It->IsValid() ? It->Get()->GetPawn() : nullptr;
                if (CanSee(Candidate, Range))
                {
                    Player = Candidate;
                    Range = FVector::Dist(GetActorLocation(), Player->GetActorLocation());
                }
            }
            Target = Player;
        }
    }
    if (!Player)
    {
        Phase = EGoblinPhase::Idle;
        return;
    }
    const FVector Offset = Player->GetActorLocation() - GetActorLocation();
    const FVector Heading = Offset.GetSafeNormal2D();
    if (!Heading.IsNearlyZero())
    {
        SetActorRotation(Heading.Rotation());
    }
    if (Offset.SizeSquared() <= 120 * 120 && CanSee(Player, 120))
    {
        GetCharacterMovement()->StopMovementImmediately();
        Phase = EGoblinPhase::Windup;
        Remaining = 0.6f;
    }
    else
    {
        Phase = EGoblinPhase::Chase;
        AddMovementInput(Heading, 1, true);
    }
}

void AWildGoblin::Animate(float DeltaSeconds)
{
    const auto* PC = GetWorld()->GetFirstPlayerController();
    if (!PC || !PC->PlayerCameraManager)
    {
        return;
    }
    if (!Ink)
    {
        Ink = Visual->CreateDynamicMaterialInstance(0);
        if (!Ink)
        {
            return;
        }
    }
    const FVector Eye = PC->PlayerCameraManager->GetCameraLocation() - GetActorLocation();
    const double Bearing = Eye.Rotation().Yaw;
    Visual->SetWorldRotation(FRotationMatrix::MakeFromXY(FRotator(0,Bearing-90,0).Vector(), -FVector::UpVector).ToQuat());
    const int32 NextView = UDirectionalSpriteComponent::SelectView(Bearing - GetActorRotation().Yaw, View, 3);
    int32 NextFrame = int32(GetWorld()->GetTimeSeconds() * 2) % 2;
    if (Phase == EGoblinPhase::Windup)
    {
        NextFrame = 6;
    }
    else if (Phase == EGoblinPhase::Strike)
    {
        NextFrame = 7;
    }
    else if (GetVelocity().SizeSquared2D() > 25)
    {
        WalkTime = FMath::Fmod(WalkTime + DeltaSeconds * float(GetVelocity().Size2D()) / 23.f, 4.f);
        NextFrame = 2 + int32(WalkTime);
    }
    if (View != NextView || Frame != NextFrame)
    {
        View = NextView;
        Frame = NextFrame;
        Ink->SetVectorParameterValue(TEXT("Cell"), FLinearColor(View, Frame, 0));
    }
}

void AWildGoblin::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if (HasAuthority())
    {
        Think(DeltaSeconds);
    }
    if (GetNetMode() != NM_DedicatedServer)
    {
        Animate(DeltaSeconds);
    }
}
