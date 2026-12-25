#include "WildHUD.h"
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
}
