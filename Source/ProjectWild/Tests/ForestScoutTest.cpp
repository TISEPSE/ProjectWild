#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "ForestTestPath.h"
#include "GameFramework/PlayerController.h"
#include "PaperFlipbookComponent.h"
#include "UnrealClient.h"
#include "WildSpriteTarget.h"

namespace
{
class FForestScoutCheck : public IAutomationLatentCommand
{
public:
    explicit FForestScoutCheck(FAutomationTestBase& InTest) : Test(InTest) {}

    virtual bool Update() override
    {
        UWorld* World = GEngine->GetCurrentPlayWorld();
        APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
        if (!PC || !World->GetMapName().EndsWith(TEXT("L_Amberwood")))
        {
            Test.AddError(TEXT("Run ScoutSight on L_Amberwood"));
            return true;
        }
        if (!bStarted)
        {
            for (TActorIterator<AWildSpriteTarget> It(World); It; ++It)
            {
                if (Scout.IsValid())
                {
                    Test.AddError(TEXT("Expected a single Scout"));
                    return true;
                }
                Scout = *It;
            }
            if (!Scout.IsValid() || !Scout->Visual->IsVisible())
            {
                Test.AddError(TEXT("Missing visible Scout"));
                return true;
            }
            Camera = World->SpawnActor<ACameraActor>();
            if (!Camera.IsValid())
            {
                Test.AddError(TEXT("Cannot create camera"));
                return true;
            }
            Previous = PC->GetViewTarget();
            Camera->GetCameraComponent()->SetFieldOfView(95);
            PC->SetViewTarget(Camera.Get());
            bStarted = true;
        }
        if (!Camera.IsValid() || !Scout.IsValid() || PC->GetViewTarget() != Camera.Get())
        {
            Test.AddError(TEXT("Lost Scout or inspection camera"));
            return Finish(PC);
        }
        if (World->GetTimeSeconds() < NextTime || FScreenshotRequest::IsScreenshotRequested())
        {
            return false;
        }
        if (Stage == 0)
        {
            if (Index == UE_ARRAY_COUNT(Distances))
            {
                return Finish(PC);
            }
            const FVector Aim = Scout->Visual->GetComponentLocation() + FVector(0, 0, 75);
            const double Range = Distances[Index] * 100;
            double Low = Aim.X;
            double High = Aim.X + Range;
            for (int32 I = 0; I < 24; ++I)
            {
                const double Mid = (Low + High) * 0.5;
                if (FVector::Distance(ForestTestPath::Eye(Mid), Aim) < Range)
                {
                    Low = Mid;
                }
                else
                {
                    High = Mid;
                }
            }
            const FVector Eye = ForestTestPath::Eye(High);
            Test.TestTrue(TEXT("Camera distance matches sample"), FMath::Abs(FVector::Distance(Eye, Aim) - Range) < 1);
            Camera->SetActorLocationAndRotation(Eye, (Aim - Eye).Rotation());
            FHitResult Hit;
            FCollisionQueryParams Query(SCENE_QUERY_STAT(ScoutSight), true, Scout.Get());
            World->LineTraceSingleByChannel(Hit, Eye, Aim, ECC_Visibility, Query);
            const auto* Mesh = Cast<UStaticMeshComponent>(Hit.GetComponent());
            const FString Blocker = Mesh ? GetNameSafe(Mesh->GetStaticMesh()) : GetNameSafe(Hit.GetComponent());
            Test.AddInfo(FString::Printf(TEXT("Scout range %d m, X=%.2f m, blocker=%s"),
                Distances[Index], High / 100, *Blocker));
            NextTime = World->GetTimeSeconds() + 0.5;
            Stage = 1;
        }
        else if (Stage == 1 || Stage == 3)
        {
            FScreenshotRequest::RequestScreenshot(false);
            ++Stage;
        }
        else if (Stage == 2)
        {
            Scout->Visual->SetVisibility(false);
            NextTime = World->GetTimeSeconds() + 0.05;
            Stage = 3;
        }
        else
        {
            Scout->Visual->SetVisibility(true);
            ++Index;
            Stage = 0;
        }
        return false;
    }

private:
    bool Finish(APlayerController* PC)
    {
        if (Scout.IsValid())
        {
            Scout->Visual->SetVisibility(true);
        }
        PC->SetViewTarget(Previous.Get());
        if (Camera.IsValid())
        {
            Camera->Destroy();
        }
        return true;
    }

    static constexpr int32 Distances[] = {10, 15, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30};
    FAutomationTestBase& Test;
    TWeakObjectPtr<AWildSpriteTarget> Scout;
    TWeakObjectPtr<ACameraActor> Camera;
    TWeakObjectPtr<AActor> Previous;
    double NextTime = 0;
    int32 Stage = 0;
    int32 Index = 0;
    bool bStarted = false;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildScoutSightTest, "ProjectWild.Forest.ScoutSight",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildScoutSightTest::RunTest(const FString& Parameters)
{
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FForestScoutCheck>(*this));
    return true;
}

#endif
