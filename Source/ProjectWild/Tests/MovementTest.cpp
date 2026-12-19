#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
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
        if (Step == 4 && Now < NextTime)
        {
            Key(EKeys::Gamepad_LeftY, IE_Axis, 1.f);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0.6f);
            Key(EKeys::Gamepad_RightY, IE_Axis, 0.3f);
        }
        if (Step == 5 && Now < NextTime)
        {
            Key(EKeys::Gamepad_LeftY, IE_Axis, 0.05f);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0.05f);
        }
        if (Step == 10 && Now < NextTime)
        {
            Key(EKeys::Gamepad_LeftX, IE_Axis, 0.6f);
        }
        if (Step == 13 || Step == 15)
        {
            const double Drop = StandingView - PC->PlayerCameraManager->GetCameraLocation().Z;
            bIntermediateView |= Drop > 8 && Drop < 56;
        }
        if (Step == 19 && Now < NextTime)
        {
            Key(EKeys::Gamepad_LeftY, IE_Axis, 1.f);
        }
        if (Step == 20 && Now < NextTime)
        {
            Key(EKeys::Gamepad_RightX, IE_Axis, 0.4f);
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
            Pitch = FRotator::NormalizeAxis(PC->GetControlRotation().Pitch);
            Delay = 0.8;
            break;
        case 4:
        {
            Test.TestTrue(TEXT("Analog sprint"), Speed > WalkSpeed + 50);
            Test.TestTrue(TEXT("Stick yaw"), PC->GetControlRotation().Yaw > Yaw + 5);
            Test.AddInfo(FString::Printf(TEXT("Stick turn: %.3f degrees"), PC->GetControlRotation().Yaw - Yaw));
            const double Raised = FRotator::NormalizeAxis(PC->GetControlRotation().Pitch) - Pitch;
            Test.TestTrue(TEXT("Stick pitch follows the inversion setting"), (Player->InvertsStickPitch() ? -Raised : Raised) > 2);
            Test.AddInfo(FString::Printf(TEXT("Stick pitch: %.3f degrees"), Raised));
            PC->SetControlRotation(FRotator(Pitch, PC->GetControlRotation().Yaw, 0));
            Key(EKeys::Gamepad_LeftThumbstick, IE_Released, 0);
            Key(EKeys::Gamepad_RightY, IE_Axis, 0);
            Key(EKeys::Gamepad_LeftY, IE_Axis, 0);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0);
            Delay = 0.5;
            break;
        }
        case 5:
            Key(EKeys::Gamepad_LeftY, IE_Axis, 0);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0);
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
            }
            Movement->StopMovementImmediately();
            Player->SetActorLocation(FVector(-2200, -700, 96));
            break;
        case 12:
            StandingView = PC->PlayerCameraManager->GetCameraLocation().Z;
            Key(EKeys::LeftControl, IE_Pressed);
            Key(EKeys::LeftShift, IE_Pressed);
            Key(EKeys::W, IE_Pressed);
            break;
        case 13:
            Test.TestTrue(TEXT("Keyboard crouch blends camera height"), bIntermediateView);
            Test.TestTrue(TEXT("Keyboard crouch"), Player->bIsCrouched);
            Test.TestTrue(TEXT("Crouch limits sprint"), Speed > 0 && Speed <= Movement->MaxWalkSpeedCrouched + 1);
            Test.TestTrue(TEXT("Lower camera"), PC->PlayerCameraManager->GetCameraLocation().Z < StandingView - 50);
            Key(EKeys::W, IE_Released, 0);
            Key(EKeys::LeftShift, IE_Released, 0);
            Key(EKeys::LeftControl, IE_Released, 0);
            Delay = 0.35;
            break;
        case 14:
            bIntermediateView = false;
            Test.TestFalse(TEXT("Standing after release"), Player->bIsCrouched);
            Test.TestTrue(TEXT("Camera restored"), FMath::Abs(PC->PlayerCameraManager->GetCameraLocation().Z - StandingView) < 3);
            Key(EKeys::Gamepad_FaceButton_Right, IE_Pressed);
            break;
        case 15:
        {
            Test.TestTrue(TEXT("Gamepad crouch blends camera height"), bIntermediateView);
            Test.TestTrue(TEXT("Gamepad crouch"), Player->bIsCrouched);
            Key(EKeys::Gamepad_FaceButton_Right, IE_Released, 0);
            if (!Player->bIsCrouched)
            {
                return true;
            }
            auto* Roof = World->SpawnActor<AActor>();
            Ceiling = Roof;
            auto* Box = NewObject<UBoxComponent>(Roof);
            Roof->SetRootComponent(Box);
            Box->InitBoxExtent(FVector(100, 100, 10));
            Box->SetCollisionProfileName(TEXT("BlockAll"));
            Box->SetWorldLocation(Location + FVector(0, 0, 90));
            Box->RegisterComponent();
            break;
        }
        case 16:
            Test.TestTrue(TEXT("Low ceiling prevents standing"), Player->bIsCrouched);
            Test.TestTrue(TEXT("Capsule fits under ceiling"), Player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() < 70);
            Key(EKeys::W, IE_Pressed);
            Delay = 1.1;
            break;
        case 17:
            Key(EKeys::W, IE_Released, 0);
            Test.TestFalse(TEXT("Stands after leaving cover"), Player->bIsCrouched);
            if (Ceiling.IsValid())
            {
                Ceiling->Destroy();
            }
            Test.TestTrue(TEXT("Walk speed restored after crouch"), FMath::IsNearlyEqual(Speed, WalkSpeed, 1.0));
            Start = Location;
            break;
        case 18:
            KeyboardStop = FVector::Dist2D(Start, Location);
            Test.TestTrue(TEXT("Keyboard controlled stop"), Speed < 1 && KeyboardStop > 0 && KeyboardStop < 30);
            break;
        case 19:
            Test.TestTrue(TEXT("Stick reaches walking speed"), FMath::IsNearlyEqual(Speed, WalkSpeed, 1.0));
            Key(EKeys::Gamepad_LeftY, IE_Axis, 0);
            Start = Location;
            Yaw = PC->GetControlRotation().Yaw;
            break;
        case 20:
        {
            const double PadStop = FVector::Dist2D(Start, Location);
            const double Turn = FMath::FindDeltaAngleDegrees(Yaw, double(PC->GetControlRotation().Yaw));
            Test.AddInfo(FString::Printf(TEXT("Braking keyboard %.2f cm, stick %.2f cm, final speed %.2f, precision turn %.2f deg"), KeyboardStop, PadStop, Speed, Turn));
            Test.TestTrue(TEXT("Stick controlled stop"), Speed < 1 && PadStop > 0 && PadStop < 30);
            Test.TestTrue(TEXT("Fine stick correction"), Turn > 4 && Turn < 12);
            Key(EKeys::Gamepad_RightX, IE_Axis, 0);
            return true;
        }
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
    double Pitch = 0;
    double StandingView = 0;
    double KeyboardStop = 0;
    bool bIntermediateView = false;
    TWeakObjectPtr<AActor> Ceiling;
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
