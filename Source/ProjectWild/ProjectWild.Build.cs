using UnrealBuildTool;

public class ProjectWild : ModuleRules
{
    public ProjectWild(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "EnhancedInput", "Paper2D" });
    }
}
