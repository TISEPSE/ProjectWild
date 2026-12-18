#include "WildFoliageBatch.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/CollisionProfile.h"

AWildFoliageBatch::AWildFoliageBatch()
{
    Instances = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Instances"));
    SetRootComponent(Instances);
    Instances->SetMobility(EComponentMobility::Static);
    Instances->SetCollisionProfileName(UCollisionProfile::NoCollision_ProfileName);
    Instances->SetGenerateOverlapEvents(false);
    Instances->SetCanEverAffectNavigation(false);
    Instances->SetCastShadow(false);
}
