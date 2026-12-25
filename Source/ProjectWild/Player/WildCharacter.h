#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "WildCharacter.generated.h"

class UCameraComponent;
class UEnhancedInputLocalPlayerSubsystem;
class UInputMappingContext;
struct FInputActionValue;

UCLASS()
class PROJECTWILD_API AWildCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    AWildCharacter();
    virtual float TakeDamage(float DamageAmount, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
    static constexpr float MaxHealth = 100.f;
    float GetHealth() const { return Health; }
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;
    bool InvertsStickPitch() const { return bInvertStickPitch; }

protected:
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    virtual void UnPossessed() override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Camera")
    TObjectPtr<UCameraComponent> Camera;

    UPROPERTY(EditDefaultsOnly, Category="Movement", meta=(ClampMin="1", Units="cm/s"))
    float WalkSpeed = 450.f;

    UPROPERTY(EditDefaultsOnly, Category="Movement", meta=(ClampMin="1", Units="cm/s"))
    float SprintSpeed = 750.f;

    UPROPERTY(EditDefaultsOnly, Category="Camera", meta=(ClampMin="0.01"))
    float MouseSensitivity = 0.1f;

    UPROPERTY(EditDefaultsOnly, Category="Camera", meta=(ClampMin="1"))
    float StickDegreesPerSecond = 210.f;

    UPROPERTY(EditDefaultsOnly, Category="Camera", meta=(ClampMin="0.01", Units="s"))
    float CrouchTransitionSeconds = 0.2f;

    UPROPERTY(EditDefaultsOnly, Category="Camera", meta=(ClampMin="0", ClampMax="1"))
    float StickPrecision = 0.45f;

    UPROPERTY(EditDefaultsOnly, Category="Camera")
    bool bInvertStickPitch = true;

private:
    UPROPERTY(Replicated, BlueprintReadOnly, Category="Health", meta=(AllowPrivateAccess="true"))
    float Health = MaxHealth;

    void Move(const FInputActionValue& Value);
    void LookMouse(const FInputActionValue& Value);
    void LookStick(const FInputActionValue& Value);
    void StartSprint();
    void ReleaseSprint();
    void ToggleSprint();
    void EndSprintToggle();
    void StopSprint();
    void UpdateSprintSpeed();
    void StartCrouch();
    void StopCrouch();
    void ReleaseMapping();

    float StandingHalfHeight = 0.f;
    float CrouchBlend = 0.f;
    bool bSprintHeld = false;
    bool bSprintToggled = false;

    UPROPERTY(Transient)
    TObjectPtr<UInputMappingContext> Mapping;

    TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> InputSubsystem;
};
