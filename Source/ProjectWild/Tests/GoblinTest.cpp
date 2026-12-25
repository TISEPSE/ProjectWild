#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "../Creatures/WildGoblin.h"
#include "../Player/WildCharacter.h"
#include "Kismet/GameplayStatics.h"
#include "Components/BoxComponent.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/WorldSettings.h"
#include "UnrealClient.h"

namespace
{
class FGoblinEncounter : public IAutomationLatentCommand
{
public:
    explicit FGoblinEncounter(FAutomationTestBase& InTest) : Test(InTest) {}

    virtual ~FGoblinEncounter() override
    {
        if (Barrier.IsValid())
        {
            Barrier->DestroyComponent();
        }
        if (Observed.IsValid())
        {
            Observed->OnStrike.Remove(Listener);
            Observed->SetActorTransform(EnemyStart);
        }
        if (Participant.IsValid())
        {
            Participant->SetActorTransform(PlayerStart);
            if (AController* Controller = Participant->GetController())
            {
                Controller->SetControlRotation(LookStart);
            }
        }
    }

    virtual bool Update() override
    {
        UWorld* World = GEngine->GetCurrentPlayWorld();
        APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
        AWildCharacter* Player = PC ? Cast<AWildCharacter>(PC->GetPawn()) : nullptr;
        if (FPlatformTime::Seconds() > Deadline)
        {
            Test.AddError(FString::Printf(TEXT("Encounter timeout at step %d"), Step));
            return true;
        }
        if (!Player)
        {
            return false;
        }
        TActorIterator<AWildGoblin> It(World);
        if (!It)
        {
            Test.AddError(TEXT("Missing goblin"));
            return true;
        }
        AWildGoblin* Enemy = *It;
        const FVector Origin = Enemy->GetActorLocation();
        const EGoblinPhase Phase = Enemy->Phase;
        if (Step == 0)
        {
            Test.TestTrue(TEXT("Initially idle"), Phase == EGoblinPhase::Idle);
            Test.TestEqual(TEXT("Full health"), Player->GetHealth(), 100.f);
            FActorSpawnParameters Params;
            Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
            AWildCharacter* Dummy = World->SpawnActor<AWildCharacter>(Player->GetActorLocation() + FVector(0,0,500), FRotator::ZeroRotator, Params);
            if (!Test.TestNotNull(TEXT("Damage probe"), Dummy))
            {
                return true;
            }
            Test.TestEqual(TEXT("Negative damage ignored"), UGameplayStatics::ApplyDamage(Dummy, -10.f, nullptr, Enemy, nullptr), 0.f);
            Test.TestEqual(TEXT("Overkill limited"), UGameplayStatics::ApplyDamage(Dummy, 150.f, nullptr, Enemy, nullptr), 100.f);
            Test.TestEqual(TEXT("No further damage"), UGameplayStatics::ApplyDamage(Dummy, 20.f, nullptr, Enemy, nullptr), 0.f);
            Test.TestEqual(TEXT("Health floor"), Dummy->GetHealth(), 0.f);
            Dummy->Destroy();
            Observed = Enemy;
            Participant = Player;
            PlayerStart = Player->GetActorTransform();
            EnemyStart = Enemy->GetActorTransform();
            LookStart = PC->GetControlRotation();
            Listener = Enemy->OnStrike.AddLambda([Count = Hits](APawn*) { ++*Count; });
            Player->SetActorLocation(Origin + FVector(-480,0,50));
            PC->SetControlRotation(FRotator(-8,0,0));
            ++Step;
        }
        else if (Step == 1 && Phase == EGoblinPhase::Chase)
        {
            ++Step;
        }
        else if (Step == 2 && Phase == EGoblinPhase::Windup)
        {
            Test.TestTrue(TEXT("Closed distance"), FVector::Dist(Player->GetActorLocation(), Origin) <= 125);
            if (FParse::Param(FCommandLine::Get(), TEXT("GoblinCapture")))
            {
                FScreenshotRequest::RequestScreenshot(TEXT("GoblinWindup"), false, true);
            }
            Player->SetActorLocation(Origin + FVector(-285,0,45));
            ++Step;
        }
        else if (Step == 3 && Phase == EGoblinPhase::Recovery)
        {
            Test.TestEqual(TEXT("Dodged"), *Hits, 0);
            Test.TestEqual(TEXT("Dodge preserves health"), Player->GetHealth(), 100.f);
            ++Step;
        }
        else if (Step == 4 && Phase == EGoblinPhase::Windup)
        {
            UBoxComponent* Wall = NewObject<UBoxComponent>(World->GetWorldSettings());
            Wall->SetBoxExtent(FVector(4,70,100));
            Wall->SetCollisionResponseToAllChannels(ECR_Ignore);
            Wall->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
            Wall->SetWorldLocation((Origin + Player->GetActorLocation()) / 2);
            Wall->RegisterComponent();
            Barrier = Wall;
            ++Step;
        }
        else if (Step == 5 && Phase == EGoblinPhase::Recovery)
        {
            Test.TestEqual(TEXT("Blocked"), *Hits, 0);
            Test.TestEqual(TEXT("Cover preserves health"), Player->GetHealth(), 100.f);
            PC->SetControlRotation((Origin - Player->GetPawnViewLocation()).Rotation());
            Barrier->DestroyComponent();
            Barrier.Reset();
            ++Step;
        }
        else if (Step == 6 && Phase == EGoblinPhase::Recovery && *Hits > 0)
        {
            Test.TestEqual(TEXT("Stationary target hit once"), *Hits, 1);
            Test.TestEqual(TEXT("Club damage"), Player->GetHealth(), 80.f);
            if (FParse::Param(FCommandLine::Get(), TEXT("GoblinCapture")))
            {
                FScreenshotRequest::RequestScreenshot(TEXT("GoblinHealth"), false, true);
            }
            ++Step;
        }
        else if (Step == 7)
        {
            Player->SetActorLocation(Origin + FVector(1900,0,400));
            ++Step;
        }
        else if (Step == 8 && Phase == EGoblinPhase::Idle)
        {
            Test.TestEqual(TEXT("No repeated damage"), Player->GetHealth(), 80.f);
            Test.TestEqual(TEXT("Disengaged"), *Hits, 1);
            return true;
        }
        return false;
    }

private:
    FAutomationTestBase& Test;
    TSharedRef<int32> Hits = MakeShared<int32>(0);
    TWeakObjectPtr<UBoxComponent> Barrier;
    TWeakObjectPtr<AWildGoblin> Observed;
    TWeakObjectPtr<APawn> Participant;
    FTransform PlayerStart;
    FTransform EnemyStart;
    FRotator LookStart;
    FDelegateHandle Listener;
    int32 Step = 0;
    double Deadline = FPlatformTime::Seconds() + 35;
};
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGoblinTest, "ProjectWild.Forest.Goblin",
    EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FGoblinTest::RunTest(const FString& Parameters)
{
    FAutomationTestFramework::Get().EnqueueLatentCommand(MakeShared<FGoblinEncounter>(*this));
    return true;
}

#endif
