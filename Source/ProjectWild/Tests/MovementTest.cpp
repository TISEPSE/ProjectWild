#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "UnrealClient.h"
#include "../Player/WildCharacter.h"

namespace
{
class FMovementRun : public IAutomationLatentCommand
{
public:
    explicit FMovementRun(FAutomationTestBase& InTest) : Test(InTest) {}

    virtual bool Update() override
    {
        UWorld* World = GEngine->GetCurrentPlayWorld();
        APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
        auto* Player = PC ? Cast<AWildCharacter>(PC->GetPawn()) : nullptr;
        if (!Player || !World->GetMapName().EndsWith(TEXT("L_Movement")))
        {
            Test.AddError(TEXT("Run in game mode on L_Movement with a possessed WildCharacter"));
            return true;
        }

        auto Key = [PC](const FKey& Button, EInputEvent Event, float Value = 1.f)
        {
            PC->InputKey(FInputKeyEventArgs::CreateSimulated(Button, Event, Value, 1));
        };
        const double Now = World->GetTimeSeconds();
        const FVector Location = Player->GetActorLocation();
        auto* Movement = Player->GetCharacterMovement();
        const double Speed = Player->GetVelocity().Size2D();
        if (Step == 4)
        {
            Key(EKeys::Gamepad_LeftY, IE_Axis, 1.f);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0.6f);
        }
        if (Step == 5)
        {
            Key(EKeys::Gamepad_LeftY, IE_Axis, 0.05f);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0.05f);
        }
        if (Step == 10)
        {
            Key(EKeys::Gamepad_LeftX, IE_Axis, 0.6f);
        }
        if (Now < NextTime)
        {
            return false;
        }

        double Delay = 0.25;
        switch (Step++)
        {
        case 0:
            if (FParse::Param(FCommandLine::Get(), TEXT("ProfileCourse")))
            {
                FVector2D Resolution;
                World->GetGameViewport()->GetViewportSize(Resolution);
                Test.AddInfo(FString::Printf(TEXT("Course viewport: %.0f x %.0f"), Resolution.X, Resolution.Y));
                PC->ConsoleCommand(TEXT("csvprofile start"));
            }
            if (FParse::Param(FCommandLine::Get(), TEXT("CaptureCourse")))
            {
                FScreenshotRequest::RequestScreenshot(false);
            }
            Test.TestTrue(TEXT("Spawn on ground"), Movement->IsMovingOnGround());
            Start = Location;
            Key(EKeys::Z, IE_Pressed);
            break;
        case 1:
            Test.TestTrue(TEXT("AZERTY forward"), Location.X > Start.X + 30);
            WalkSpeed = Speed;
            Key(EKeys::Z, IE_Released, 0);
            Key(EKeys::W, IE_Pressed);
            Key(EKeys::D, IE_Pressed);
            break;
        case 2:
            Test.TestTrue(TEXT("WASD diagonal"), Player->GetVelocity().X > 100 && Player->GetVelocity().Y > 100);
            Test.TestTrue(TEXT("Diagonal speed capped"), Speed <= WalkSpeed + 1);
            Key(EKeys::W, IE_Released, 0);
            Key(EKeys::D, IE_Released, 0);
            Key(EKeys::SpaceBar, IE_Pressed);
            Key(EKeys::MouseX, IE_Axis, 50.f);
            break;
        case 3:
            Test.TestTrue(TEXT("Keyboard jump"), Location.Z > Start.Z + 30);
            Test.TestTrue(TEXT("Mouse yaw"), FMath::IsNearlyEqual(PC->GetControlRotation().Yaw, 5.0, 0.1));
            Test.AddInfo(FString::Printf(TEXT("Mouse yaw for 50 units: %.3f"), PC->GetControlRotation().Yaw));
            Key(EKeys::SpaceBar, IE_Released, 0);
            Key(EKeys::Gamepad_LeftThumbstick, IE_Pressed);
            Yaw = PC->GetControlRotation().Yaw;
            Delay = 0.8;
            break;
        case 4:
            Test.TestTrue(TEXT("Analog sprint"), Speed > WalkSpeed + 50);
            Test.TestTrue(TEXT("Stick yaw"), PC->GetControlRotation().Yaw > Yaw + 5);
            Test.AddInfo(FString::Printf(TEXT("Stick turn: %.3f degrees"), PC->GetControlRotation().Yaw - Yaw));
            Key(EKeys::Gamepad_LeftThumbstick, IE_Released, 0);
            Key(EKeys::Gamepad_LeftY, IE_Axis, 0);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0);
            Delay = 0.5;
            break;
        case 5:
            Test.TestTrue(TEXT("Stick dead zone and braking"), Speed < 1);
            Test.TestTrue(TEXT("Sprint released"), FMath::IsNearlyEqual(double(Movement->MaxWalkSpeed), WalkSpeed, 1.0));
            Start = Location;
            Key(EKeys::Gamepad_FaceButton_Bottom, IE_Pressed);
            break;
        case 6:
            Test.TestTrue(TEXT("Gamepad jump"), Location.Z > Start.Z + 30);
            Key(EKeys::Gamepad_FaceButton_Bottom, IE_Released, 0);
            Delay = 0.8;
            break;
        case 7:
            Test.TestTrue(TEXT("Landed"), Movement->IsMovingOnGround());
            PC->SetControlRotation(FRotator::ZeroRotator);
            Player->SetActorLocation(FVector(300, 0, 96));
            Key(EKeys::LeftShift, IE_Pressed);
            Key(EKeys::W, IE_Pressed);
            Delay = 1.3;
            break;
        case 8:
            Test.TestTrue(TEXT("Keyboard sprint up ramp"), Location.X > 1000 && Location.Z > 280 && Speed > WalkSpeed);
            Key(EKeys::LeftShift, IE_Released, 0);
            Player->SetActorLocation(FVector(2700, 0, 96));
            Delay = 0.9;
            break;
        case 9:
            Key(EKeys::W, IE_Released, 0);
            Test.TestTrue(TEXT("Boundary blocks player"), Location.X > 2850 && Location.X < 2940 && Speed < 1);
            Player->SetActorLocation(FVector(-2200, 0, 96));
            Delay = 0.45;
            break;
        case 10:
            Test.TestTrue(TEXT("Partial analog strafe"), Player->GetVelocity().Y > 50 && Speed < WalkSpeed - 20);
            Key(EKeys::Gamepad_LeftX, IE_Axis, 0);
            Key(EKeys::Q, IE_Pressed);
            break;
        case 11:
            Test.TestTrue(TEXT("Direction reversal"), Player->GetVelocity().Y < -100);
            Key(EKeys::Q, IE_Released, 0);
            if (FParse::Param(FCommandLine::Get(), TEXT("ProfileCourse")))
            {
                PC->ConsoleCommand(TEXT("csvprofile stop"));
                Delay = 0.75;
                break;
            }
            return true;
        case 12:
            return true;
        }
        NextTime = Now + Delay;
        return false;
    }

private:
    FAutomationTestBase& Test;
    int32 Step = 0;
    double NextTime = 0;
    double WalkSpeed = 0;
    double Yaw = 0;
    FVector Start = FVector::ZeroVector;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FWildMovementTest, "ProjectWild.Player.Movement",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FWildMovementTest::RunTest(const FString& Parameters)
{
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FMovementRun>(*this));
    return true;
}

#endif
