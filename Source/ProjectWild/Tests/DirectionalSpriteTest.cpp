#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "WildSpriteTarget.h"
#include "../Components/DirectionalSpriteComponent.h"
#include "Components/BoxComponent.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"
#include "PaperSprite.h"
#include "PaperSpriteComponent.h"
#include "UnrealClient.h"

namespace
{
class FSpriteOrbit : public IAutomationLatentCommand
{
public:
    FSpriteOrbit(FAutomationTestBase& InTest, AWildSpriteTarget* InTarget, AWildSpriteTarget* InWalker)
        : Test(InTest), Target(InTarget), Walker(InWalker), WalkStart(InWalker->GetActorLocation()) {}

    virtual bool Update() override
    {
        if (!Target.IsValid() || !Walker.IsValid())
        {
            Test.AddError(TEXT("Missing sprite test targets"));
            return true;
        }
        UWorld* World = Target->GetWorld();
        if (World->GetTimeSeconds() < NextTime)
        {
            return false;
        }
        APlayerController* PC = World->GetFirstPlayerController();
        if (!PC || !PC->GetPawn())
        {
            Test.AddError(TEXT("Missing player"));
            return true;
        }

        if (Index >= 0)
        {
            bMoved |= FVector::Dist2D(WalkStart, Walker->GetActorLocation()) > 10;
            const auto* Views = Target->Directions.Get();
            Test.TestEqual(TEXT("View from player position"), Views->CurrentView, Index);
            Test.TestTrue(TEXT("Body heading unchanged"), Target->GetActorForwardVector().X < -0.999);
            Test.TestTrue(TEXT("Idle clip"), Target->Visual->GetFlipbook() == Views->IdleViews[Index]);
            Test.TestTrue(TEXT("Walker clip"), Walker->Directions->WalkViews.Contains(Walker->Visual->GetFlipbook()));
            if (FParse::Param(FCommandLine::Get(), TEXT("CaptureOrbit")) && !bCaptured)
            {
                FScreenshotRequest::RequestScreenshot(false);
                bCaptured = true;
                NextTime = World->GetTimeSeconds() + 0.1;
                return false;
            }
        }
        if (++Index == 8)
        {
            Test.TestTrue(TEXT("Movement independent of observer"), bMoved);
            return true;
        }
        const FRotator Facing(0, 180 + Index * 45, 0);
        const FVector Viewpoint = Facing.Vector() * 335 + FVector(0, 0, 96);
        PC->GetPawn()->SetActorLocation(Viewpoint);
        PC->SetControlRotation(FRotator(-15, Index * 45, 0));
        NextTime = World->GetTimeSeconds() + 0.2;
        bCaptured = false;
        return false;
    }

private:
    FAutomationTestBase& Test;
    TWeakObjectPtr<AWildSpriteTarget> Target;
    TWeakObjectPtr<AWildSpriteTarget> Walker;
    FVector WalkStart;
    double NextTime = 0;
    int32 Index = -1;
    bool bCaptured = false;
    bool bMoved = false;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildSpriteTest, "ProjectWild.Sprites.Orbit",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildSpriteTest::RunTest(const FString& Parameters)
{
    using FView = UDirectionalSpriteComponent;
    TestEqual(TEXT("Wrap"), FView::SelectView(359, 0, 3), 0);
    TestEqual(TEXT("Hold at boundary"), FView::SelectView(24, 0, 3), 0);
    TestEqual(TEXT("Leave sector"), FView::SelectView(26, 0, 3), 1);
    TestEqual(TEXT("Hold on return"), FView::SelectView(20, 1, 3), 1);
    TestEqual(TEXT("Cross back"), FView::SelectView(19, 1, 3), 0);
    TestEqual(TEXT("Negative angle"), FView::SelectView(-26, 0, 3), 7);
    UWorld* World = GEngine->GetCurrentPlayWorld();
    if (!World || !World->GetMapName().EndsWith(TEXT("L_Directions")))
    {
        AddError(TEXT("Run in game mode on L_Directions"));
        return false;
    }
    AWildSpriteTarget* Standing = nullptr;
    AWildSpriteTarget* Walking = nullptr;
    for (TActorIterator<AWildSpriteTarget> It(World); It; ++It)
    {
        AWildSpriteTarget* Target = *It;
        const bool bWalk = Target->TravelDistance > 0;
        (bWalk ? Walking : Standing) = Target;
        auto* Component = Target->Directions.Get();
        const auto& Views = bWalk ? Component->WalkViews : Component->IdleViews;
        if (!TestEqual(TEXT("Eight views"), Views.Num(), 8))
        {
            return false;
        }
        for (int32 Index = 0; Index < 8; ++Index)
        {
            if (!TestNotNull(TEXT("Clip loaded"), Views[Index].Get()))
            {
                return false;
            }
            TestEqual(TEXT("Frame count"), Views[Index]->GetNumFrames(), bWalk ? 4 : 2);
            if (bWalk)
            {
                constexpr int32 PoseOrder[] = {2, 5, 4, 3};
                for (int32 Key = 0; Key < UE_ARRAY_COUNT(PoseOrder); ++Key)
                {
                    const UPaperSprite* Pose = Views[Index]->GetSpriteAtFrame(Key);
                    if (!TestNotNull(TEXT("Walk pose"), Pose))
                    {
                        return false;
                    }
                    const FString Expected = Views[Index]->GetName().Replace(TEXT("FB_Scout_Walk_"), TEXT("SPR_Scout_"))
                        + FString::Printf(TEXT("_%d"), PoseOrder[Key]);
                    TestEqual(TEXT("Support and swing alternate"), Pose->GetName(), Expected);
                    const double FootTravel = 8.0 / Pose->GetPixelsPerUnrealUnit();
                    const double BodyTravel = AWildSpriteTarget::TravelSpeed * Views[Index]->GetTotalDuration() * 0.5;
                    TestTrue(TEXT("Support foot stays planted between contacts"), FMath::Abs(FootTravel - BodyTravel) < 0.01);
                }
            }
            const FVector Pivot = Target->Visual->GetComponentLocation();
            const FVector Offset = Target->GetActorForwardVector().RotateAngleAxis(45.0 * Index, FVector::UpVector) * 400;
            Target->Visual->SetPlaybackPosition(Target->Visual->GetFlipbookLength() * 0.65f, false);
            Component->UpdateView(Pivot + Offset + FVector(0, 0, 800));
            TestEqual(TEXT("Elevated angle"), Component->CurrentView, Index);
            TestTrue(TEXT("Correct flipbook"), Target->Visual->GetFlipbook() == Views[Index]);
            TestTrue(TEXT("Preserved phase"), FMath::IsNearlyEqual(Target->Visual->GetPlaybackPosition(), 0.65f * Views[Index]->GetTotalDuration(), 0.001f));
            Component->UpdateView(Pivot + FVector(0, 0, 1000));
            TestEqual(TEXT("Overhead stability"), Component->CurrentView, Index);
        }
    }
    if (!TestNotNull(TEXT("Idle target"), Standing) || !TestNotNull(TEXT("Walking target"), Walking))
    {
        return false;
    }
    const FVector PlanePoint(0, 0, 500);
    const FRotator Slope(15, 0, 0);
    const FVector Normal = Slope.RotateVector(FVector::UpVector);
    AActor* Ramp = World->SpawnActor<AActor>();
    auto* Surface = NewObject<UBoxComponent>(Ramp);
    Ramp->SetRootComponent(Surface);
    Surface->InitBoxExtent(FVector(200, 200, 5));
    Surface->SetCollisionProfileName(TEXT("BlockAll"));
    Surface->SetWorldLocationAndRotation(PlanePoint - Normal * 5, Slope);
    Surface->RegisterComponent();
    auto* OnSlope = World->SpawnActor<AWildSpriteTarget>(PlanePoint + FVector::UpVector * 80, FRotator::ZeroRotator);
    if (TestNotNull(TEXT("Slope target"), OnSlope))
    {
        TestTrue(TEXT("Foot anchor follows slope"), OnSlope->Visual->GetComponentLocation().Equals(
            PlanePoint + FVector::UpVector * 1.5, 0.1));
        TestTrue(TEXT("Shadow follows slope"), OnSlope->ContactShadow->IsVisible() &&
            FMath::Abs(OnSlope->ContactShadow->GetRightVector().Dot(Normal)) > 0.999);
        OnSlope->Destroy();
    }
    Ramp->Destroy();
    AddInfo(TEXT("Walk support checked on eight views and 15 degree slope"));
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FSpriteOrbit>(*this, Standing, Walking));
    return true;
}

#endif
