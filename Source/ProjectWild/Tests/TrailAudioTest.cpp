#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "../Environment/AmberwoodAudio.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Sound/SoundWave.h"

namespace
{
class FGrassDetour : public IAutomationLatentCommand
{
public:
    explicit FGrassDetour(FAutomationTestBase& InTest) : Test(InTest) {}

    virtual bool Update() override
    {
        UWorld* World = GEngine->GetCurrentPlayWorld();
        APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
        if (!PC || !PC->GetCharacter() || !World->GetMapName().EndsWith(TEXT("L_Amberwood")))
        {
            Test.AddError(TEXT("Run GrassDetour from the Amberwood entrance"));
            return true;
        }
        const double Now = World->GetTimeSeconds();
        const FVector Position = PC->GetCharacter()->GetActorLocation();
        if (Start < 0)
        {
            int32 Count = 0;
            for (TActorIterator<AAmberwoodAudio> It(World); It; ++It)
            {
                ++Count;
                Test.TestTrue(TEXT("Looping forest"), It->Forest && It->Forest->IsLooping());
                Test.TestEqual(TEXT("Gravel variants"), It->Gravel.Num(), 6);
                Test.TestEqual(TEXT("Grass variants"), It->Grass.Num(), 6);
                for (const auto* Bank : {&It->Grass, &It->Gravel})
                {
                    for (const auto& Wave : *Bank)
                    {
                        Test.TestTrue(TEXT("One-shot footstep"), Wave && !Wave->IsLooping());
                    }
                }
            }
            Test.TestEqual(TEXT("Single local audio actor"), Count, 1);
            Test.TestTrue(TEXT("Starts on path"), FTrailStride::IsTrail(Position));
            Start = Now;
            PC->SetControlRotation(FRotator::ZeroRotator);
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::D, IE_Pressed, 1.f, 1));
        }
        if (Now - Start < 1.15)
        {
            return false;
        }
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::D, IE_Released, 0.f, 1));
        Test.TestTrue(TEXT("Reached grass"), !FTrailStride::IsTrail(Position));
        Test.AddInfo(FString::Printf(TEXT("Grass detour Y=%.1f cm"), Position.Y));
        return true;
    }

private:
    FAutomationTestBase& Test;
    double Start = -1;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildGrassDetour, "ProjectWild.Audio.GrassDetour",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildGrassDetour::RunTest(const FString& Parameters)
{
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FGrassDetour>(*this));
    return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildTrailAudioTest, "ProjectWild.Audio.Stride",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildTrailAudioTest::RunTest(const FString& Parameters)
{
    TestTrue(TEXT("Path entrance"), FTrailStride::IsTrail(FVector::ZeroVector));
    TestFalse(TEXT("Grass outside path"), FTrailStride::IsTrail(FVector(0, 250, 0)));
    TestTrue(TEXT("Mill approach"), FTrailStride::IsTrail(FVector(5600, 360, 0)));
    for (int32 Rate : {45, 120})
    {
        auto Count = [Rate](double Speed, bool bCrouched, bool bGrounded)
        {
            FTrailStride State;
            int32 Total = 0;
            for (int32 Frame = 0; Frame < Rate * 10; ++Frame)
            {
                Total += State.Advance(Speed / Rate, Speed, bGrounded, bCrouched);
            }
            return Total;
        };
        TestEqual(TEXT("Standing still"), Count(0, false, true), 0);
        TestEqual(TEXT("Airborne"), Count(450, false, false), 0);
        TestEqual(TEXT("Crouching"), Count(225, true, true), 16);
        TestEqual(TEXT("Walking"), Count(450, false, true), 23);
        TestEqual(TEXT("Sprinting"), Count(750, false, true), 33);
    }
    FTrailStride State;
    TestFalse(TEXT("Teleport"), State.Advance(1000, 450, true, false));
    return true;
}

#endif
