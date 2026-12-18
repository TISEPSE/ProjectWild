#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "../Player/WildCharacter.h"

namespace
{
void CheckForestCollisions(FAutomationTestBase& Test, UWorld* World, const UCapsuleComponent* Capsule)
{
    TSet<FString> Oaks;
    bool bCheckedLeftOak = false;
    int32 BlockingPlants = 0;
    for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
    {
        UStaticMeshComponent* Component = It->GetStaticMeshComponent();
        const FString Name = GetNameSafe(Component->GetStaticMesh());
        const bool bBlocks = Component->IsQueryCollisionEnabled() && Component->GetCollisionResponseToChannel(ECC_Pawn) == ECR_Block;
        if (Name.StartsWith(TEXT("SM_Oak")))
        {
            const FTransform Transform = Component->GetComponentTransform();
            const FVector Base = Transform.GetLocation();
            const bool bLeftOak = FVector::Dist2D(Base, FVector(440, -455, 0)) < 1;
            if (!Oaks.Contains(Name) || bLeftOak)
            {
                FHitResult Hit;
                const FVector Center = Transform.TransformPosition(FVector(0, 0, 145));
                const FVector Start = Center + FVector(0, 300, 0);
                Test.TestTrue(Name + TEXT(" blocks the player from the trail"),
                    bBlocks && Component->SweepComponent(Hit, Start, Center, FQuat::Identity, Capsule->GetCollisionShape(), false));
                const FVector Above = Transform.TransformPosition(FVector(-60, 0, 1500));
                const FVector Crown = Transform.TransformPosition(FVector(-60, 0, 1050));
                Test.TestFalse(Name + TEXT(" lets the capsule through the canopy"),
                    Component->SweepComponent(Hit, Above, Crown, FQuat::Identity, Capsule->GetCollisionShape(), false));
                Oaks.Add(Name);
                bCheckedLeftOak |= bLeftOak;
            }
        }
        else if (Name.StartsWith(TEXT("SM_Fern")) || Name.StartsWith(TEXT("SM_WildGrass")) || Name == TEXT("SM_Hazel"))
        {
            BlockingPlants += bBlocks ? 1 : 0;
        }
    }
    Test.TestTrue(TEXT("Checked the left oak at the entrance"), bCheckedLeftOak);
    Test.TestEqual(TEXT("Checked oak variants"), Oaks.Num(), 4);
    Test.TestEqual(TEXT("Blocking undergrowth"), BlockingPlants, 0);
}

class FForestTraverse : public IAutomationLatentCommand
{
public:
    explicit FForestTraverse(FAutomationTestBase& InTest) : Test(InTest) {}

    virtual bool Update() override
    {
        UWorld* World = GEngine->GetCurrentPlayWorld();
        APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
        auto* Player = PC ? Cast<AWildCharacter>(PC->GetPawn()) : nullptr;
        if (!Player || !World->GetMapName().EndsWith(TEXT("L_Amberwood")))
        {
            Test.AddError(TEXT("Run with a possessed WildCharacter on L_Amberwood"));
            return true;
        }
        const double Now = World->GetTimeSeconds();
        if (EndTime > 0)
        {
            return Now >= EndTime;
        }

        const FVector P = Player->GetActorLocation() / 100.0;
        if (StartTime < 0)
        {
            CheckForestCollisions(Test, World, Player->GetCapsuleComponent());
            FVector2D Resolution;
            World->GetGameViewport()->GetViewportSize(Resolution);
            Test.AddInfo(FString::Printf(TEXT("Forest viewport: %.0f x %.0f"), Resolution.X, Resolution.Y));
            StartTime = Now;
            if (bProfile)
            {
                PC->ConsoleCommand(TEXT("csvprofile start"));
            }
            if (!bGamepad)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.f, 1));
            }
        }
        if (bGamepad)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftY, IE_Axis, 1.f, 1));
        }

        const double X = P.X + 1.65;
        const double Y = 2.8 * FMath::Sin(0.152 * X) - 1.4 * FMath::Sin(0.305 * X);
        const double Yaw = FMath::RadiansToDegrees(FMath::Atan2(Y - P.Y, X - P.X));
        PC->SetControlRotation(FRotator(-4, Yaw, 0));
        if (!Player->GetCharacterMovement()->IsMovingOnGround())
        {
            AirTime += World->GetDeltaSeconds();
        }
        static constexpr double Shots[] = {0, 9, 22, 38, 49};
        if (bCapture && Shot < UE_ARRAY_COUNT(Shots) && P.X >= Shots[Shot])
        {
            FScreenshotRequest::RequestScreenshot(false);
            ++Shot;
        }
        if (P.X >= 56 || Now - StartTime > 20 || P.Z < -3)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(bGamepad ? EKeys::Gamepad_LeftY : EKeys::W,
                bGamepad ? IE_Axis : IE_Released, 0.f, 1));
            if (bProfile)
            {
                PC->ConsoleCommand(TEXT("csvprofile stop"));
            }
            Test.AddInfo(FString::Printf(TEXT("Forest endpoint %.2f %.2f %.2f m, time %.2f s, airborne %.3f s"), P.X, P.Y, P.Z, Now - StartTime, AirTime));
            Test.TestTrue(TEXT("Reached the mill clearing"), P.X >= 56 && P.Z > 4 && FMath::Abs(P.Y - 3.6) < 1.5);
            Test.TestTrue(TEXT("Maintained ground contact"), AirTime < 0.15);
            EndTime = Now + 1;
        }
        return false;
    }

private:
    FAutomationTestBase& Test;
    const bool bCapture = FParse::Param(FCommandLine::Get(), TEXT("CaptureForest"));
    const bool bProfile = FParse::Param(FCommandLine::Get(), TEXT("ProfileForest"));
    const bool bGamepad = FParse::Param(FCommandLine::Get(), TEXT("ForestPad"));
    double StartTime = -1;
    double EndTime = 0;
    double AirTime = 0;
    int32 Shot = 0;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildForestTest, "ProjectWild.Forest.Traverse",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildForestTest::RunTest(const FString& Parameters)
{
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FForestTraverse>(*this));
    return true;
}

#endif
