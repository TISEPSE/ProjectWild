#include "DirectionalSpriteComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "GameFramework/PlayerController.h"
#include "PaperFlipbook.h"
#include "PaperFlipbookComponent.h"

UDirectionalSpriteComponent::UDirectionalSpriteComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
    PrimaryComponentTick.bAllowTickOnDedicatedServer = false;
    IdleViews.SetNum(8);
    WalkViews.SetNum(8);
}

void UDirectionalSpriteComponent::BeginPlay()
{
    Super::BeginPlay();
    Sprite = GetOwner()->FindComponentByClass<UPaperFlipbookComponent>();
    if (!ensure(Sprite))
    {
        SetComponentTickEnabled(false);
    }
}

int32 UDirectionalSpriteComponent::SelectView(double Angle, int32 Previous, float Margin)
{
    if (Previous >= 0 && Previous < 8 &&
        FMath::Abs(FMath::FindDeltaAngleDegrees(Previous * 45.0, Angle)) <= 22.5 + Margin)
    {
        return Previous;
    }
    return FMath::FloorToInt(FRotator::ClampAxis(Angle + 22.5) / 45.0) % 8;
}

void UDirectionalSpriteComponent::UpdateView(const FVector& CameraLocation)
{
    if (!Sprite)
    {
        return;
    }
    const FVector Offset = CameraLocation - Sprite->GetComponentLocation();
    if (Offset.SizeSquared2D() >= 1.0)
    {
        const double Bearing = FMath::RadiansToDegrees(FMath::Atan2(Offset.Y, Offset.X));
        const double Angle = FRotator::NormalizeAxis(Bearing - GetOwner()->GetActorRotation().Yaw);
        CurrentView = SelectView(Angle, CurrentView, Hysteresis);
        Sprite->SetWorldRotation(FRotator(0, Bearing - 90.0, 0));
    }
    else if (CurrentView == INDEX_NONE)
    {
        CurrentView = 0;
    }

    const bool bUseWalk = bWalking && WalkViews.IsValidIndex(CurrentView) && WalkViews[CurrentView];
    const auto& Views = bUseWalk ? WalkViews : IdleViews;
    UPaperFlipbook* Clip = Views.IsValidIndex(CurrentView) ? Views[CurrentView].Get() : nullptr;
    if (Clip && Clip != Sprite->GetFlipbook())
    {
        const float Duration = Sprite->GetFlipbookLength();
        const float Phase = Duration > 0.f && bUseWalk == bPlayingWalk ? Sprite->GetPlaybackPosition() / Duration : 0.f;
        Sprite->SetFlipbook(Clip);
        Sprite->SetPlaybackPosition(Phase * Sprite->GetFlipbookLength(), false);
        bPlayingWalk = bUseWalk;
    }
}

void UDirectionalSpriteComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* TickFunction)
{
    Super::TickComponent(DeltaTime, TickType, TickFunction);
    const APlayerController* PC = GetWorld()->GetFirstPlayerController();
    if (PC && PC->PlayerCameraManager)
    {
        UpdateView(PC->PlayerCameraManager->GetCameraLocation());
    }
}
