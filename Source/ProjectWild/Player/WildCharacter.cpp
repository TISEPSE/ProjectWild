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
    Movement->MaxAcceleration = 4800.f;
    Movement->BrakingDecelerationWalking = 3600.f;
    Movement->GroundFriction = 7.f;
    Movement->MaxStepHeight = 35.f;
    Movement->GravityScale = 1.6f;
    Movement->JumpZVelocity = 560.f;
    Movement->AirControl = 0.4f;
}

void AWildCharacter::BeginPlay()
{
    Super::BeginPlay();
    StopSprint();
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
    auto* JumpAction = Action(TEXT("IA_Jump"), EInputActionValueType::Boolean);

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
    Mapping->MapKey(StickAction, EKeys::Gamepad_Right2D).Modifiers.Add(NewObject<UInputModifierDeadZone>(Mapping));
    Mapping->MapKey(MouseAction, EKeys::Mouse2D);
    Mapping->MapKey(SprintAction, EKeys::LeftShift);
    Mapping->MapKey(SprintAction, EKeys::Gamepad_LeftThumbstick);
    Mapping->MapKey(JumpAction, EKeys::SpaceBar);
    Mapping->MapKey(JumpAction, EKeys::Gamepad_FaceButton_Bottom);

    Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AWildCharacter::Move);
    Input->BindAction(MouseAction, ETriggerEvent::Triggered, this, &AWildCharacter::LookMouse);
    Input->BindAction(StickAction, ETriggerEvent::Triggered, this, &AWildCharacter::LookStick);
    Input->BindAction(SprintAction, ETriggerEvent::Started, this, &AWildCharacter::StartSprint);
    Input->BindAction(JumpAction, ETriggerEvent::Started, this, &AWildCharacter::Jump);
    for (ETriggerEvent Event : {ETriggerEvent::Completed, ETriggerEvent::Canceled})
    {
        Input->BindAction(SprintAction, Event, this, &AWildCharacter::StopSprint);
        Input->BindAction(JumpAction, Event, this, &AWildCharacter::StopJumping);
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
    const FVector2D Delta = Value.Get<FVector2D>() * StickDegreesPerSecond * GetWorld()->GetDeltaSeconds();
    AddControllerYawInput(Delta.X);
    AddControllerPitchInput(Delta.Y);
}

void AWildCharacter::StartSprint()
{
    GetCharacterMovement()->MaxWalkSpeed = SprintSpeed;
}

void AWildCharacter::StopSprint()
{
    GetCharacterMovement()->MaxWalkSpeed = WalkSpeed;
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
    Super::UnPossessed();
}

void AWildCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    ReleaseMapping();
    Super::EndPlay(EndPlayReason);
}
