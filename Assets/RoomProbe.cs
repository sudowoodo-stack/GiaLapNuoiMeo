using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public partial class Home
{
    HDAdditionalReflectionData roomProbe;
    RenderTexture roomCube;
    int probeKey=-1;

    void InitRoomProbe(){
        var go=new GameObject("Room reflections");
        go.transform.position=new Vector3(0,1.45f,0);
        var source=go.AddComponent<ReflectionProbe>();
        source.importance=1;
        source.size=new Vector3(5.2f,3.1f,6.2f);
        roomProbe=go.AddComponent<HDAdditionalReflectionData>();
        go.SetActive(false);
        roomProbe.influenceVolume.boxSize=source.size;
        roomProbe.weight=1;
        roomProbe.fadeDistance=12;
        roomProbe.settingsRaw.proxySettings.useInfluenceVolumeAsProxyVolume=true;
        roomProbe.settingsRaw.cubeResolution.useOverride=true;
        roomProbe.settingsRaw.cubeResolution.@override=CubeReflectionResolution.CubeReflectionResolution128;
        roomProbe.mode=ProbeSettings.Mode.Custom;
        roomProbe.multiplier=.4f;
        roomCube=HDRenderUtilities.CreateReflectionProbeRenderTarget(128,UnityEngine.Experimental.Rendering.GraphicsFormat.R16G16B16A16_SFloat);
        roomProbe.customTexture=roomCube;
        source.customBakedTexture=roomCube;
    }

    void TickRoomProbe(){
        if(outside||riding){
            if(probeKey>=0){roomProbe.gameObject.SetActive(false);probeKey=-1;}
            return;
        }
        if(active>=0||performing||jumping||pending||lightTime!=minutes)return;
        int period=morning?0:minutes<1155?1:2;
        int key=(period<<5)|Lighting;
        if(key==probeKey)return;
        // Capture once per light change. Exclude the probe from its own cubemap.
        roomProbe.gameObject.SetActive(false);
        var position=ProbeCapturePositionSettings.ComputeFrom(roomProbe,null);
        HDRenderUtilities.Render(roomProbe.settings,position,roomCube,out var lens,out var pose);
        roomCube.GenerateMips();
        roomProbe.customRenderData=new HDProbe.RenderData(lens,pose);
        roomProbe.gameObject.SetActive(true);
        probeKey=key;
    }
}
