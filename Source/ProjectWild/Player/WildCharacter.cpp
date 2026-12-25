#include "WildCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/LocalPlayer.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Net/UnrealNetwork.h"

void AWildCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AWildCharacter, Health);
}

float AWildCharacter::TakeDamage(float DamageAmount, const FDamageEvent& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
    if (!HasAuthority() || !CanBeDamaged() || Health <= 0.f || !FMath::IsFinite(DamageAmount) || DamageAmount <= 0.f)
    {
        return 0.f;
    }
    const float Applied = FMath::Min(Health, DamageAmount);
    Health -= Applied;
    Super::TakeDamage(Applied, DamageEvent, EventInstigator, DamageCauser);
    return Applied;
}

AWildCharacter::AWildCharacter()
{
    GetCapsuleComponent()->InitCapsuleSize(36.f, 92.f);
    bUseControllerRotationYaw = true;
    BaseEyeHeight = 78.f;
    Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
    Camera->SetupAttachment(GetCapsuleComponent());
    Camera->SetRelativeLocation(FVector(0, 0, BaseEyeHeight));
    Camera->bUsePawnControlRotation = true;
    Camera->FieldOfView = 95.f;

    UCharacterMovementComponent* Movement = GetCharacterMovement();
    Movement->GetNavAgentPropertiesRef().bCanCrouch = true;
    Movement->SetCrouchedHalfHeight(60.f);
    Movement->MaxWalkSpeedCrouched = 225.f;
    CrouchedEyeHeight = 46.f;
    Movement->MaxAcceleration = 4800.f;
    Movement->BrakingDecelerationWalking = 4200.f;
    Movement->GroundFriction = 9.f;
    Movement->bUseSeparateBrakingFriction = true;
    Movement->BrakingFriction = 4.f;
    Movement->BrakingFrictionFactor = 1.f;
    Movement->MaxStepHeight = 35.f;
    Movement->GravityScale = 1.6f;
    Movement->JumpZVelocity = 560.f;
    Movement->AirControl = 0.4f;
}

void AWildCharacter::BeginPlay()
{
    StandingHalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    Super::BeginPlay();
    StopSprint();
}

void AWildCharacter::CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult)
{
    Super::CalcCamera(DeltaTime, OutResult);
    if (StandingHalfHeight <= 0.f)
    {
        return;
    }

    const float HalfDrop = StandingHalfHeight - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    CrouchBlend = FMath::FInterpConstantTo(CrouchBlend, bIsCrouched ? 1.f : 0.f, DeltaTime,
        1.f / FMath::Max(CrouchTransitionSeconds, 0.01f));
    const float ViewDrop = 2.f * (StandingHalfHeight - GetCharacterMovement()->GetCrouchedHalfHeight()
        * GetCapsuleComponent()->GetShapeScale()) * FMath::SmoothStep(0.f, 1.f, CrouchBlend);
    OutResult.Location.Z += HalfDrop - ViewDrop;

    if (ViewDrop < HalfDrop * 2.f)
    {
        FHitResult Hit;
        const FCollisionQueryParams Params(SCENE_QUERY_STAT(CrouchHeadroom), false, this);
        const FVector Top = OutResult.Location + FVector(0, 0, 12);
        if (GetWorld()->LineTraceSingleByChannel(Hit, GetActorLocation(), Top, ECC_Pawn, Params))
        {
            OutResult.Location.Z = Hit.Location.Z - 12.f;
        }
    }
}

void AWildCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    ReleaseMapping();
    auto* Input = CastChecked<UEnhancedInputComponent>(PlayerInputComponent);
    auto* PC = CastChecked<APlayerController>(GetController());
    InputSubsystem = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
    if (!ensure(InputSubsystem.IsValid()))
    {
        return;
    }

    Mapping = NewObject<UInputMappingContext>(this);
    auto Action = [this](FName Name, EInputActionValueType Type)
    {
        UInputAction* Result = NewObject<UInputAction>(Mapping, Name);
        Result->ValueType = Type;
        return Result;
    };
    auto* MoveAction = Action(TEXT("IA_Move"), EInputActionValueType::Axis2D);
    auto* MouseAction = Action(TEXT("IA_LookMouse"), EInputActionValueType::Axis2D);
    auto* StickAction = Action(TEXT("IA_LookStick"), EInputActionValueType::Axis2D);
    auto* SprintAction = Action(TEXT("IA_Sprint"), EInputActionValueType::Boolean);
    auto* SprintToggleAction = Action(TEXT("IA_SprintToggle"), EInputActionValueType::Boolean);
    auto* JumpAction = Action(TEXT("IA_Jump"), EInputActionValueType::Boolean);
    auto* CrouchAction = Action(TEXT("IA_Crouch"), EInputActionValueType::Boolean);

    MoveAction->AccumulationBehavior = EInputActionAccumulationBehavior::Cumulative;
    for (const FKey& Key : {EKeys::W, EKeys::Z, EKeys::S, EKeys::A, EKeys::Q, EKeys::D})
    {
        auto& KeyMapping = Mapping->MapKey(MoveAction, Key);
        if (Key == EKeys::S || Key == EKeys::A || Key == EKeys::Q)
        {
            KeyMapping.Modifiers.Add(NewObject<UInputModifierNegate>(Mapping));
        }
        if (Key == EKeys::W || Key == EKeys::Z || Key == EKeys::S)
        {
            KeyMapping.Modifiers.Add(NewObject<UInputModifierSwizzleAxis>(Mapping));
        }
    }
    Mapping->MapKey(MoveAction, EKeys::Gamepad_Left2D).Modifiers.Add(NewObject<UInputModifierDeadZone>(Mapping));
    auto& StickMapping = Mapping->MapKey(StickAction, EKeys::Gamepad_Right2D);
    StickMapping.Modifiers.Add(NewObject<UInputModifierDeadZone>(Mapping));
    if (bInvertStickPitch)
    {
        auto* InvertPitch = NewObject<UInputModifierNegate>(Mapping);
        InvertPitch->bX = false;
        InvertPitch->bY = true;
        InvertPitch->bZ = false;
        StickMapping.Modifiers.Add(InvertPitch);
    }
    Mapping->MapKey(MouseAction, EKeys::Mouse2D);
    Mapping->MapKey(SprintAction, EKeys::LeftShift);
    Mapping->MapKey(SprintToggleAction, EKeys::Gamepad_LeftThumbstick);
    Mapping->MapKey(JumpAction, EKeys::SpaceBar);
    Mapping->MapKey(JumpAction, EKeys::Gamepad_FaceButton_Bottom);
    Mapping->MapKey(CrouchAction, EKeys::LeftControl);
    Mapping->MapKey(CrouchAction, EKeys::Gamepad_FaceButton_Right);

    Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AWildCharacter::Move);
    Input->BindAction(MouseAction, ETriggerEvent::Triggered, this, &AWildCharacter::LookMouse);
    Input->BindAction(StickAction, ETriggerEvent::Triggered, this, &AWildCharacter::LookStick);
    Input->BindAction(MoveAction, ETriggerEvent::Completed, this, &AWildCharacter::EndSprintToggle);
    Input->BindAction(SprintAction, ETriggerEvent::Started, this, &AWildCharacter::StartSprint);
    Input->BindAction(SprintToggleAction, ETriggerEvent::Started, this, &AWildCharacter::ToggleSprint);
    Input->BindAction(JumpAction, ETriggerEvent::Started, this, &AWildCharacter::Jump);
    Input->BindAction(CrouchAction, ETriggerEvent::Started, this, &AWildCharacter::StartCrouch);
    for (ETriggerEvent Event : {ETriggerEvent::Completed, ETriggerEvent::Canceled})
    {
        Input->BindAction(SprintAction, Event, this, &AWildCharacter::ReleaseSprint);
        Input->BindAction(JumpAction, Event, this, &AWildCharacter::StopJumping);
        Input->BindAction(CrouchAction, Event, this, &AWildCharacter::StopCrouch);
    }
    InputSubsystem->AddMappingContext(Mapping, 0);
}

void AWildCharacter::Move(const FInputActionValue& Value)
{
    const FVector2D Axis = Value.Get<FVector2D>().GetClampedToMaxSize(1.0);
    const FRotationMatrix Heading(FRotator(0, GetControlRotation().Yaw, 0));
    AddMovementInput(Heading.GetUnitAxis(EAxis::X), Axis.Y);
    AddMovementInput(Heading.GetUnitAxis(EAxis::Y), Axis.X);
}

void AWildCharacter::LookMouse(const FInputActionValue& Value)
{
    const FVector2D Delta = Value.Get<FVector2D>() * MouseSensitivity;
    AddControllerYawInput(Delta.X);
    AddControllerPitchInput(Delta.Y);
}

void AWildCharacter::LookStick(const FInputActionValue& Value)
{
    const FVector2D Axis = Value.Get<FVector2D>().GetClampedToMaxSize(1.0);
    const double Response = 1.0 - StickPrecision * (1.0 - Axis.Size());
    const FVector2D Delta = Axis * Response * StickDegreesPerSecond * GetWorld()->GetDeltaSeconds();
    AddControllerYawInput(Delta.X);
    AddControllerPitchInput(Delta.Y);
}

void AWildCharacter::StartSprint()
{
    bSprintHeld = true;
    UpdateSprintSpeed();
}

void AWildCharacter::ReleaseSprint()
{
    bSprintHeld = false;
    UpdateSprintSpeed();
}

void AWildCharacter::ToggleSprint()
{
    bSprintToggled = !bSprintToggled;
    UpdateSprintSpeed();
}

void AWildCharacter::EndSprintToggle()
{
    bSprintToggled = false;
    UpdateSprintSpeed();
}

void AWildCharacter::StopSprint()
{
    bSprintHeld = false;
    bSprintToggled = false;
    UpdateSprintSpeed();
}

void AWildCharacter::UpdateSprintSpeed()
{
    GetCharacterMovement()->MaxWalkSpeed = bSprintHeld || bSprintToggled ? SprintSpeed : WalkSpeed;
}

void AWildCharacter::StartCrouch()
{
    Crouch();
}

void AWildCharacter::StopCrouch()
{
    UnCrouch();
}

void AWildCharacter::ReleaseMapping()
{
    if (InputSubsystem.IsValid() && Mapping)
    {
        InputSubsystem->RemoveMappingContext(Mapping);
    }
    InputSubsystem.Reset();
    Mapping = nullptr;
}

void AWildCharacter::UnPossessed()
{
    ReleaseMapping();
    StopSprint();
    StopJumping();
    StopCrouch();
    Super::UnPossessed();
}

void AWildCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    ReleaseMapping();
    Super::EndPlay(EndPlayReason);
}
