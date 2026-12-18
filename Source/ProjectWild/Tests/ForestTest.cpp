#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/LevelStreaming.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "../Environment/WildFoliageBatch.h"
#include "../Player/WildCharacter.h"

namespace
{
void CheckForestCollisions(FAutomationTestBase& Test, UWorld* World, const UCapsuleComponent* Capsule)
{
    TSet<FString> Oaks;
    bool bCheckedLeftOak = false;
    int32 IndividualPlants = 0;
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
            ++IndividualPlants;
        }
    }
    Test.TestTrue(TEXT("Checked the left oak at the entrance"), bCheckedLeftOak);
    Test.TestEqual(TEXT("Checked oak variants"), Oaks.Num(), 4);
    Test.TestEqual(TEXT("Individual plants outside batches"), IndividualPlants, 0);
}

TSet<FName> CheckForestCells(FAutomationTestBase& Test, UWorld* World)
{
    TSet<FName> Loaded;
    int32 Total = 0;
    for (const ULevelStreaming* Cell : World->GetStreamingLevels())
    {
        if (Cell && Cell->GetWorldAssetPackageName().Contains(TEXT("L_Undergrowth_")))
        {
            ++Total;
            if (Cell->IsLevelLoaded())
            {
                Loaded.Add(Cell->GetWorldAssetPackageFName());
            }
        }
    }

    int32 Plants = 0;
    int32 Batches = 0;
    for (TActorIterator<AWildFoliageBatch> It(World); It; ++It)
    {
        const auto* Mesh = It->Instances.Get();
        Test.TestFalse(TEXT("Foliage has no collision"), Mesh->IsCollisionEnabled());
        Test.TestTrue(TEXT("Foliage has mesh and instances"), Mesh->GetStaticMesh() && Mesh->GetInstanceCount() > 0);
        Plants += Mesh->GetInstanceCount();
        ++Batches;
    }
    Test.AddInfo(FString::Printf(TEXT("Forest cells loaded %d/%d, visible batches %d, plants %d"), Loaded.Num(), Total, Batches, Plants));
    Test.TestTrue(TEXT("Only nearby cells are loaded"), !Loaded.IsEmpty() && Loaded.Num() < Total);
    Test.TestTrue(TEXT("Visible foliage batches"), Plants > 0 && Plants > Batches);
    return Loaded;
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
            if (Now < EndTime)
            {
                return false;
            }
            const TSet<FName> FinalCells = CheckForestCells(Test, World);
            const TSet<FName>& MillCells = bReturning ? TurnCells : FinalCells;
            Test.TestTrue(TEXT("Approaching the mill loaded new cells"), !MillCells.Difference(StartCells).IsEmpty());
            Test.TestTrue(TEXT("Distant start cells unloaded"), !StartCells.Difference(MillCells).IsEmpty());
            if (bRoundTrip)
            {
                Test.TestTrue(TEXT("Starting cells restored on return"), bReturning &&
                    FinalCells.Num() == StartCells.Num() && StartCells.Difference(FinalCells).IsEmpty());
            }
            return true;
        }

        if (bCheckShrubs && !bShrubCaptured)
        {
            if (ShrubTime < 0)
            {
                FVector Eye;
                FRotator View;
                Player->GetActorEyesViewPoint(Eye, View);
                double Best = TNumericLimits<double>::Max();
                for (TActorIterator<AWildFoliageBatch> It(World); It; ++It)
                {
                    const auto* Mesh = It->Instances.Get();
                    if (GetNameSafe(Mesh->GetStaticMesh()) != TEXT("SM_Hazel"))
                    {
                        continue;
                    }
                    Test.TestEqual(TEXT("Shrub detail levels"), Mesh->GetStaticMesh()->GetNumLODs(), 3);
                    for (int32 Index = 0; Index < Mesh->GetInstanceCount(); ++Index)
                    {
                        FTransform Transform;
                        if (!Mesh->GetInstanceTransform(Index, Transform, true))
                        {
                            continue;
                        }
                        const double Scale = Transform.GetScale3D().Z;
                        const FVector Offset = Transform.TransformPosition(FVector(0, 0, 90)) - Eye;
                        if (Offset.Size() > Scale*175 && Offset.Size()/Scale < Best)
                        {
                            Best = Offset.Size()/Scale;
                            View = Offset.Rotation();
                        }
                    }
                }
                Test.TestTrue(TEXT("Nearby shrub for visual inspection"), Best < 1000);
                PC->SetControlRotation(View);
                ShrubTime = Now + 1.5;
            }
            if (Now >= ShrubTime)
            {
                FScreenshotRequest::RequestScreenshot(false);
                bShrubCaptured = true;
            }
            return false;
        }
        const FVector P = Player->GetActorLocation() / 100.0;
        if (StartTime < 0)
        {
            CheckForestCollisions(Test, World, Player->GetCapsuleComponent());
            StartCells = CheckForestCells(Test, World);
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

        const double X = P.X + (bReturning ? -1.65 : 1.65);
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
        const bool bAtMill = P.X >= 56 && P.Z > 4 && FMath::Abs(P.Y - 3.6) < 1.5;
        if (bRoundTrip && !bReturning && bAtMill)
        {
            TurnCells = CheckForestCells(Test, World);
            bReturning = true;
            return false;
        }
        const bool bReached = bRoundTrip ? (bReturning && P.X <= 0.25 && FMath::Abs(P.Y) < 1) : bAtMill;
        if (bReached || Now - StartTime > (bRoundTrip ? 40 : 20) || P.Z < -3)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(bGamepad ? EKeys::Gamepad_LeftY : EKeys::W,
                bGamepad ? IE_Axis : IE_Released, 0.f, 1));
            if (bProfile)
            {
                PC->ConsoleCommand(TEXT("csvprofile stop"));
            }
            Test.AddInfo(FString::Printf(TEXT("Forest endpoint %.2f %.2f %.2f m, time %.2f s, airborne %.3f s"), P.X, P.Y, P.Z, Now - StartTime, AirTime));
            Test.TestTrue(TEXT("Reached the route endpoint"), bReached);
            Test.TestTrue(TEXT("Maintained ground contact"), AirTime < 0.15);
            EndTime = Now + 1;
        }
        return false;
    }

private:
    FAutomationTestBase& Test;
    TSet<FName> StartCells;
    TSet<FName> TurnCells;
    const bool bRoundTrip = FParse::Param(FCommandLine::Get(), TEXT("ForestReturn"));
    bool bReturning = false;
    const bool bCheckShrubs = FParse::Param(FCommandLine::Get(), TEXT("CheckShrubs"));
    bool bShrubCaptured = false;
    double ShrubTime = -1;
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
