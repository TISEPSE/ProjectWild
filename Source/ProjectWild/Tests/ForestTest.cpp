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
#include "ProfilingDebugging/CsvProfiler.h"
#include "UObject/UObjectGlobals.h"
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
        else if (Name.StartsWith(TEXT("SM_WildGrass")))
        {
            ++IndividualPlants;
        }
    }
    Test.TestTrue(TEXT("Checked the left oak at the entrance"), bCheckedLeftOak);
    Test.TestEqual(TEXT("Checked oak variants"), Oaks.Num(), 4);
    Test.TestEqual(TEXT("Individual plants outside batches"), IndividualPlants, 0);
}

enum class EForestCheckpoint
{
    Entrance,
    Mill
};

TSet<FName> CheckForestCells(FAutomationTestBase& Test, UWorld* World, EForestCheckpoint Checkpoint)
{
    TSet<FName> Loaded;
    TArray<FString> Visible;
    int32 Total = 0;
    for (const ULevelStreaming* Cell : World->GetStreamingLevels())
    {
        if (Cell && Cell->GetWorldAssetPackageName().Contains(TEXT("L_Undergrowth_")))
        {
            ++Total;
            if (Cell->IsLevelLoaded())
            {
                Loaded.Add(Cell->GetWorldAssetPackageFName());
                if (Cell->IsLevelVisible())
                {
                    Visible.Add(Cell->GetWorldAssetPackageName());
                }
            }
        }
    }

    const bool bMill = Checkpoint == EForestCheckpoint::Mill;
    const int32 First = bMill ? 2 : 0;
    const int32 Last = bMill ? 8 : 5;
    Test.TestEqual(TEXT("Amberwood streaming sector count"), Total, 9);
    for (int32 Index = First; Index <= Last; ++Index)
    {
        const FString Suffix = FString::Printf(TEXT("L_Undergrowth_%d"), Index);
        const bool bVisible = Visible.ContainsByPredicate([&Suffix](const FString& Path)
        {
            return Path.EndsWith(Suffix);
        });
        Test.TestTrue(FString::Printf(TEXT("%s loaded and visible at %s"), *Suffix, bMill ? TEXT("mill") : TEXT("entrance")), bVisible);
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
    explicit FForestTraverse(FAutomationTestBase& InTest) : Test(InTest)
    {
        FParse::Value(FCommandLine::Get(), TEXT("ForestLoops="), Loops);
        Loops = FMath::Clamp(Loops, 1, 30);
        bRoundTrip = bInspect || Loops > 1 || FParse::Param(FCommandLine::Get(), TEXT("ForestReturn"));
    }

    virtual ~FForestTraverse() override
    {
        if (PreGC.IsValid())
        {
            FCoreUObjectDelegates::GetPreGarbageCollectDelegate().Remove(PreGC);
            FCoreUObjectDelegates::GetPostGarbageCollect().Remove(PostGC);
        }
    }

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
            if (bGamepad)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftY, IE_Axis, 0.f, 1));
            }
            if (Now < EndTime)
            {
                return false;
            }
            const double Drift = FVector::Dist2D(Player->GetActorLocation(), ReleasePosition);
            Test.AddInfo(FString::Printf(TEXT("Travel after input release %.1f cm"), Drift));
            Test.TestTrue(TEXT("Stopped within one metre of release"), Drift < 100.0);
            const TSet<FName> FinalCells = CheckForestCells(Test, World, bReturning ? EForestCheckpoint::Entrance : EForestCheckpoint::Mill);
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

        const FVector P = Player->GetActorLocation() / 100.0;
        if (StartTime < 0)
        {
            if (bCaptureSprint && (!bInspect || bCapture))
            {
                Test.AddError(TEXT("Use -CaptureSprint with -InspectTrail and without -CaptureForest"));
                return true;
            }
            if (bProfile && (bInspect || bCapture))
            {
                Test.AddError(TEXT("Run visual checks separately from -ProfileForest"));
                return true;
            }
            CheckForestCollisions(Test, World, Player->GetCapsuleComponent());
            StartCells = CheckForestCells(Test, World, EForestCheckpoint::Entrance);
            FVector2D Resolution;
            World->GetGameViewport()->GetViewportSize(Resolution);
            Test.AddInfo(FString::Printf(TEXT("Forest viewport: %.0f x %.0f"), Resolution.X, Resolution.Y));
            StartTime = Now;
            if (bProfile)
            {
                PC->ConsoleCommand(TEXT("csvprofile start"));
                PreGC = FCoreUObjectDelegates::GetPreGarbageCollectDelegate().AddLambda([]()
                {
                    CSV_EVENT_GLOBAL(TEXT("ForestGCStart"));
                });
                PostGC = FCoreUObjectDelegates::GetPostGarbageCollect().AddLambda([]()
                {
                    CSV_EVENT_GLOBAL(TEXT("ForestGCEnd"));
                });
            }
            if (!bGamepad)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.f, 1));
            }
        }
        if (bInspect && InspectTrail(PC, Player, P, Now))
        {
            return false;
        }
        if (bGamepad)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftY, IE_Axis, 1.f, 1));
        }

        const double X = P.X + (bReturning ? -1.65 : 1.65);
        const double Offset = bInspect && !bReturning ? FMath::Clamp(1.25 - FMath::Abs(X - 4.4) * 0.38, 0.0, 1.25) : 0.0;
        const double Y = 2.8 * FMath::Sin(0.152 * X) - 1.4 * FMath::Sin(0.305 * X) - Offset;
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
            if (bProfile)
            {
                CSV_EVENT_GLOBAL(TEXT("ForestMill%d"), Loop);
            }
            TurnCells = CheckForestCells(Test, World, EForestCheckpoint::Mill);
            Test.TestTrue(TEXT("Mill sectors changed on this pass"), !TurnCells.Difference(StartCells).IsEmpty()
                && !StartCells.Difference(TurnCells).IsEmpty());
            bReturning = true;
            return false;
        }
        const bool bReached = bRoundTrip ? (bReturning && P.X <= 0.25 && FMath::Abs(P.Y) < 1) : bAtMill;
        if (bReturning && bReached && Loop < Loops)
        {
            if (bProfile)
            {
                CSV_EVENT_GLOBAL(TEXT("ForestReturn%d"), Loop);
            }
            const TSet<FName> ReturnedCells = CheckForestCells(Test, World, EForestCheckpoint::Entrance);
            Test.TestTrue(TEXT("Restored sectors between loops"), ReturnedCells.Num() == StartCells.Num()
                && StartCells.Difference(ReturnedCells).IsEmpty());
            ++Loop;
            bReturning = false;
            return false;
        }
        if (bReached || Now - StartTime > (bRoundTrip ? 40 * Loop : 20) || P.Z < -3)
        {
            if (bInspect)
            {
                SetButton(PC, SprintKey(), false);
                Test.TestEqual(TEXT("Captured both approaches to the arch"), ArchShots, 4);
                if (bCaptureSprint)
                {
                    Test.TestTrue(TEXT("Sampled both sprint directions"), SprintOut > 1 && SprintBack > 1);
                }
                Test.TestTrue(TEXT("Walked crouched beside the roots"), bWalkedLow);
            }
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(bGamepad ? EKeys::Gamepad_LeftY : EKeys::W,
                bGamepad ? IE_Axis : IE_Released, 0.f, 1));
            if (bProfile)
            {
                PC->ConsoleCommand(TEXT("csvprofile stop"));
            }
            Test.AddInfo(FString::Printf(TEXT("Forest endpoint %.2f %.2f %.2f m, time %.2f s, airborne %.3f s"), P.X, P.Y, P.Z, Now - StartTime, AirTime));
            Test.TestTrue(TEXT("Reached the route endpoint"), bReached);
            Test.TestEqual(TEXT("Completed planned passes"), Loop, Loops);
            Test.TestTrue(TEXT("Maintained ground contact"), AirTime < 0.15);
            ReleasePosition = Player->GetActorLocation();
            EndTime = Now + 1;
        }
        return false;
    }

private:
    static void SetButton(APlayerController* PC, FKey Key, bool bPressed)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key, bPressed ? IE_Pressed : IE_Released, bPressed ? 1.f : 0.f, 1));
    }

    FKey SprintKey() const
    {
        return bGamepad ? EKeys::Gamepad_LeftThumbstick : EKeys::LeftShift;
    }

    bool InspectTrail(APlayerController* PC, AWildCharacter* Player, const FVector& P, double Now)
    {
        const FKey CrouchKey = bGamepad ? EKeys::Gamepad_FaceButton_Right : EKeys::LeftControl;
        if (P.X >= 2.6 && RootStage < 3)
        {
            if (bGamepad)
            {
                PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftY, IE_Axis, 0.f, 1));
            }
            if (RootStage == 0)
            {
                if (!bGamepad)
                {
                    SetButton(PC, EKeys::W, false);
                }
                PC->SetControlRotation(FRotator(-17, -61, 0));
                NextView = Now + 0.65;
                RootStage = 1;
            }
            if (Now < NextView)
            {
                return true;
            }
            Test.AddInfo(FString::Printf(TEXT("Oak stop X=%.3f Y=%.3f"), P.X, P.Y));
            Test.TestEqual(TEXT("Posture beside the left oak"), bool(Player->bIsCrouched), RootStage == 2);
            FScreenshotRequest::RequestScreenshot(false);
            if (RootStage++ == 1)
            {
                SetButton(PC, CrouchKey, true);
                NextView = Now + 0.65;
            }
            return true;
        }
        if (RootStage == 3)
        {
            if (!bGamepad)
            {
                SetButton(PC, EKeys::W, true);
            }
            RootStage = 4;
        }
        if (RootStage == 4 && P.X >= 3.8 && P.X < 4.8)
        {
            Test.AddInfo(FString::Printf(TEXT("Oak pass X=%.3f Y=%.3f crouched=%d"), P.X, P.Y, Player->bIsCrouched));
            bWalkedLow |= P.Y < -0.4 && Player->bIsCrouched;
        }
        if (RootStage == 4 && P.X >= 5.6)
        {
            SetButton(PC, CrouchKey, false);
            RootStage = 5;
        }
        if (bReleaseSprintToggle)
        {
            SetButton(PC, SprintKey(), false);
            bReleaseSprintToggle = false;
        }
        const bool bSprintSection = P.X > 8 && P.X < 21;
        if (bSprintSection != bSprinting)
        {
            SetButton(PC, SprintKey(), bGamepad || bSprintSection);
            bReleaseSprintToggle = bGamepad;
            bSprinting = bSprintSection;
        }
        static constexpr double Points[] = {11, 16, 19, 14};
        const bool bSprintSample = bCaptureSprint && FMath::Abs(P.X - 18.5) <= 1.0;
        if (bSprintSample)
        {
            Test.TestTrue(TEXT("Sprinting across streaming boundary"), Player->GetVelocity().Size2D() > 600);
            Test.AddInfo(FString::Printf(TEXT("Sprint sample X=%.3f"), P.X));
            ++(bReturning ? SprintBack : SprintOut);
            FScreenshotRequest::RequestScreenshot(false);
        }
        if (ArchShots < UE_ARRAY_COUNT(Points) && bReturning == (ArchShots >= 2)
            && (bReturning ? P.X <= Points[ArchShots] : P.X >= Points[ArchShots]))
        {
            Test.TestTrue(TEXT("Sprinting upright at the arch"), !Player->bIsCrouched && Player->GetVelocity().Size2D() > 600);
            if (!bSprintSample)
            {
                FScreenshotRequest::RequestScreenshot(false);
            }
            ++ArchShots;
        }
        return false;
    }

    FAutomationTestBase& Test;
    FVector ReleasePosition = FVector::ZeroVector;
    TSet<FName> StartCells;
    TSet<FName> TurnCells;
    int32 Loops = 1;
    int32 Loop = 1;
    FDelegateHandle PreGC;
    FDelegateHandle PostGC;
    bool bRoundTrip = false;
    const bool bInspect = FParse::Param(FCommandLine::Get(), TEXT("InspectTrail"));
    const bool bCaptureSprint = FParse::Param(FCommandLine::Get(), TEXT("CaptureSprint"));
    int32 SprintOut = 0;
    int32 SprintBack = 0;
    int32 RootStage = 0;
    int32 ArchShots = 0;
    double NextView = 0;
    bool bSprinting = false;
    bool bReleaseSprintToggle = false;
    bool bWalkedLow = false;
    bool bReturning = false;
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
