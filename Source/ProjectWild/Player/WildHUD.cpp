#include "WildHUD.h"
#include "WildCharacter.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"

void AWildHUD::DrawHUD()
{
    Super::DrawHUD();
    if (!Canvas || !GEngine)
    {
        return;
    }

    const double Now = FPlatformTime::Seconds();
    if (SampleStart == 0 || Now - SampleStart > 2.0)
    {
        SampleStart = Now;
        Frames = 0;
        Label = TEXT("-- FPS");
    }
    else
    {
        ++Frames;
        const double Elapsed = Now - SampleStart;
        if (Elapsed >= 0.25)
        {
            Label = FString::Printf(TEXT("%d FPS"), FMath::RoundToInt(Frames / Elapsed));
            Frames = 0;
            SampleStart = Now;
        }
    }

    UFont* Font = GEngine->GetMediumFont();
    const float Scale = FMath::Clamp(Canvas->SizeY / 1080.f, 0.85f, 2.f);
    float Width = 0;
    float Height = 0;
    GetTextSize(TEXT("8888 FPS"), Width, Height, Font, 1.25f * Scale);
    DrawRect(FLinearColor(0.005f, 0.008f, 0.006f, 0.72f), 12 * Scale, 12 * Scale,
        Width + 16 * Scale, Height + 8 * Scale);
    DrawText(Label, FLinearColor::White, 20 * Scale, 16 * Scale, Font, 1.25f * Scale);

    const AWildCharacter* Player = Cast<AWildCharacter>(GetOwningPawn());
    if (Player && GetWorld()->GetMapName().EndsWith(TEXT("L_Amberwood")))
    {
        const float Ratio = Player->GetHealth() / AWildCharacter::MaxHealth;
        const float Left = 22 * Scale;
        const float Top = Canvas->SizeY - 54 * Scale;
        const FLinearColor Fill = Ratio > 0.25f ? FLinearColor(0.82f, 0.12f, 0.07f) : FLinearColor(1.f, 0.36f, 0.04f);
        DrawRect(FLinearColor(0.012f, 0.008f, 0.006f, 0.85f), Left, Top, 224 * Scale, 32 * Scale);
        DrawRect(FLinearColor(0.16f, 0.05f, 0.04f), Left + 10 * Scale, Top + 11 * Scale, 138 * Scale, 10 * Scale);
        DrawRect(Fill, Left + 10 * Scale, Top + 11 * Scale, 138 * Scale * Ratio, 10 * Scale);
        DrawText(FString::Printf(TEXT("%d PV"), FMath::CeilToInt(Player->GetHealth())), FLinearColor::White,
            Left + 158 * Scale, Top + 8 * Scale, Font, 1.2f * Scale);
    }
}
