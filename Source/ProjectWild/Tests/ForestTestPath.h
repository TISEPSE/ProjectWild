#pragma once

#include "CoreMinimal.h"

namespace ForestTestPath
{
inline FVector Eye(double X)
{
    const double M = X / 100;
    const double Hill = (M - 55) / 10;
    const double Y = 280 * FMath::Sin(0.00152 * X) - 140 * FMath::Sin(0.00305 * X);
    const double Z = 165 + 100 * (0.045 * M - 0.8 * FMath::Sin(0.123 * M) - 0.25 * FMath::Sin(0.32 * M)
        + 2.4 * FMath::Exp(-Hill * Hill));
    return FVector(X, Y, Z);
}
}
