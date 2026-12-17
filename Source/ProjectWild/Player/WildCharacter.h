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
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;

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

private:
    void Move(const FInputActionValue& Value);
    void LookMouse(const FInputActionValue& Value);
    void LookStick(const FInputActionValue& Value);
    void StartSprint();
    void StopSprint();
    void StartCrouch();
    void StopCrouch();
    void ReleaseMapping();

    float StandingHalfHeight = 0.f;
    float ViewDrop = 0.f;

    UPROPERTY(Transient)
    TObjectPtr<UInputMappingContext> Mapping;

    TWeakObjectPtr<UEnhancedInputLocalPlayerSubsystem> InputSubsystem;
};
