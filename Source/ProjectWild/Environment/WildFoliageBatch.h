#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "WildFoliageBatch.generated.h"

class UInstancedStaticMeshComponent;

UCLASS()
class PROJECTWILD_API AWildFoliageBatch : public AActor
{
    GENERATED_BODY()

public:
    AWildFoliageBatch();

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Foliage")
    TObjectPtr<UInstancedStaticMeshComponent> Instances;
};
