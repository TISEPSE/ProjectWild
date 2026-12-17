using UnrealBuildTool;

public class ProjectWildEditorTarget : TargetRules
{
    public ProjectWildEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_8;
        ExtraModuleNames.Add("ProjectWild");
    }
}
