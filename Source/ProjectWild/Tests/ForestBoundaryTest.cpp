#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Camera/CameraActor.h"
#include "Engine/Engine.h"
#include "Engine/LevelStreaming.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "UnrealClient.h"

namespace
{
class FForestBoundaryCheck : public IAutomationLatentCommand
{
public:
    explicit FForestBoundaryCheck(FAutomationTestBase& InTest) : Test(InTest)
    {
    }

    virtual bool Update() override
    {
        UWorld* World = GEngine->GetCurrentPlayWorld();
        APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
        if (!PC || !World->GetMapName().EndsWith(TEXT("L_Amberwood")))
        {
            Test.AddError(TEXT("Run the boundary test on L_Amberwood"));
            return true;
        }

        const double Now = World->GetTimeSeconds();
        if (Step == INDEX_NONE)
        {
            PreviousView = PC->GetViewTarget();
            Camera = World->SpawnActor<ACameraActor>();
            if (!Camera.IsValid())
            {
                Test.AddError(TEXT("Could not create the inspection camera"));
                return true;
            }
            PC->SetViewTarget(Camera.Get());
            MoveToStep(Now);
            return false;
        }
        if (!Camera.IsValid() || PC->GetViewTarget() != Camera.Get())
        {
            Test.AddError(TEXT("Lost the inspection camera"));
            return Finish(PC);
        }

        FVector Eye;
        FRotator View;
        PC->GetPlayerViewPoint(Eye, View);
        const bool bAligned = FMath::Abs(Eye.X - PositionX()) < 0.5
            && View.Vector().Dot(Camera->GetActorForwardVector()) > 0.999;
        const int32 Visible = VisibleMask(World);
        if (!bAligned || !MatchesPosition(Visible))
        {
            if (Now - Started > 5.0 || bTurning)
            {
                Test.AddError(FString::Printf(TEXT("Boundary X=%.1f cm, eye X=%.1f, visible mask %03x, turning %d"),
                    PositionX(), Eye.X, Visible, bTurning));
                return Finish(PC);
            }
            StableSince = Now;
            return false;
        }
        if (bTurning && Visible != BeforeTurn)
        {
            Test.AddError(FString::Printf(TEXT("Visibility changed at X=%.1f cm during turn: %03x to %03x"),
                PositionX(), BeforeTurn, Visible));
            return Finish(PC);
        }
        if (bTurning && bCapture && Step % 3 == 1)
        {
            ++TurnFrame;
            if (TurnFrame == 1 || TurnFrame == 4 || TurnFrame == 10 || TurnFrame == 15)
            {
                FScreenshotRequest::RequestScreenshot(false);
                Test.AddInfo(FString::Printf(TEXT("Turn sample X=%.0f frame=%d"), PositionX(), TurnFrame));
                return false;
            }
            if (TurnFrame < 15)
            {
                return false;
            }
        }
        if (Now - StableSince < 0.35)
        {
            return false;
        }
        if (!bTurning)
        {
            BeforeTurn = Visible;
            bTurning = true;
            TurnFrame = 0;
            Camera->SetActorRotation(FRotator(0, IsReturning() ? 0 : 180, 0));
            StableSince = Now;
            return false;
        }
        Test.AddInfo(FString::Printf(TEXT("Boundary turn X=%.1f cm, visible mask %03x"), PositionX(), Visible));
        if (Step + 1 == 2 * StepsPerPass)
        {
            return Finish(PC);
        }
        MoveToStep(Now);
        return false;
    }

private:
    bool IsReturning() const
    {
        return Step >= StepsPerPass;
    }

    double PositionX() const
    {
        const int32 Sample = IsReturning() ? 2 * StepsPerPass - 1 - Step : Step;
        return Boundaries[Sample / 3] + (Sample % 3 - 1) * 10.0;
    }

    void MoveToStep(double Now)
    {
        ++Step;
        bTurning = false;
        Started = StableSince = Now;
        const double X = PositionX();
        const double Y = 280 * FMath::Sin(0.00152 * X) - 140 * FMath::Sin(0.00305 * X);
        double Z = 650;
        if (bCapture)
        {
            const double M = X / 100;
            const double Hill = (M - 55) / 10;
            Z = 165 + 100 * (0.045 * M - 0.8 * FMath::Sin(0.123 * M) - 0.25 * FMath::Sin(0.32 * M)
                + 2.4 * FMath::Exp(-Hill * Hill));
        }
        Camera->SetActorLocationAndRotation(FVector(X, Y, Z), FRotator(0, IsReturning() ? 180 : 0, 0));
    }

    static int32 VisibleMask(const UWorld* World)
    {
        int32 Mask = 0;
        for (const ULevelStreaming* Cell : World->GetStreamingLevels())
        {
            if (Cell && Cell->IsLevelLoaded() && Cell->IsLevelVisible())
            {
                const FString Path = Cell->GetWorldAssetPackageName();
                if (Path.Contains(TEXT("L_Undergrowth_")) && FChar::IsDigit(Path[Path.Len() - 1]))
                {
                    Mask |= 1 << (Path[Path.Len() - 1] - '0');
                }
            }
        }
        return Mask;
    }

    bool MatchesPosition(int32 Visible) const
    {
        for (int32 Index = 0; Index < 9; ++Index)
        {
            const double Center = -700.0 + Index * 1000.0;
            const double Distance = FMath::Abs(PositionX() - Center);
            if (Distance != 4450.0 && ((Visible & (1 << Index)) != 0) != (Distance < 4450.0))
            {
                return false;
            }
        }
        return true;
    }

    bool Finish(APlayerController* PC)
    {
        PC->SetViewTarget(PreviousView.Get());
        if (Camera.IsValid())
        {
            Camera->Destroy();
        }
        return true;
    }

    static constexpr double Boundaries[] = {850, 1850, 2850, 3750, 4750, 5750};
    static constexpr int32 StepsPerPass = 3 * UE_ARRAY_COUNT(Boundaries);
    FAutomationTestBase& Test;
    TWeakObjectPtr<ACameraActor> Camera;
    TWeakObjectPtr<AActor> PreviousView;
    int32 Step = INDEX_NONE;
    int32 BeforeTurn = 0;
    int32 TurnFrame = 0;
    const bool bCapture = FParse::Param(FCommandLine::Get(), TEXT("CaptureTurns"));
    double Started = 0;
    double StableSince = 0;
    bool bTurning = false;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildForestBoundaryTest, "ProjectWild.Forest.Boundaries",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildForestBoundaryTest::RunTest(const FString& Parameters)
{
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FForestBoundaryCheck>(*this));
    return true;
}

#endif
