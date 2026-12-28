using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;
using Stopwatch = System.Diagnostics.Stopwatch;

public partial class Home
{
    bool balancedGraphics;
    public bool IsBalancedGraphics => balancedGraphics;

    void SetBalanced(bool enabled){
        balancedGraphics=enabled;
        // Retain window occlusion behind curtains and furniture at a quarter of the texels.
        window.GetComponent<HDAdditionalLightData>().SetShadowResolution(enabled?256:512);
        GameObject.Find("Litter bounce").GetComponent<Light>().shadows=enabled?LightShadows.None:LightShadows.Soft;
        // At distance the fur ribbons are expensive in six point-light shadow views.
        // Keep the floor contact mesh and restore the original casting mode up close.
        for(int i=0;i<midSkin.Length;i++)
            if(midSkin[i])midSkin[i].shadowCastingMode=enabled?UnityEngine.Rendering.ShadowCastingMode.Off:coat[i].shadowCastingMode;
        var profile=roomLight.profile;
        if(profile.TryGet<GlobalIllumination>(out var gi))gi.enable.Override(!enabled);
        if(profile.TryGet<ScreenSpaceReflection>(out var ssr))ssr.enabled.Override(!enabled);
    }

    IEnumerator CheckFrames(){
        const int count=80;
        var samples=new double[count];
        bool native=System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-native1080")>=0;
        var dir=Directory.CreateDirectory(native?"Art/QA/Native1080":"Art/QA/Frames");
        var rt=new RenderTexture(native?1920:1600,native?1080:900,24,RenderTextureFormat.ARGB32){useDynamicScale=!native};
        var img=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        eye.enabled=false;
        eye.targetTexture=rt;
        hd.allowDynamicResolution=!native;
        Debug.Log($"MUC GPU {SystemInfo.graphicsDeviceName} {SystemInfo.graphicsDeviceType} dynamic={hd.allowDynamicResolution} cap={Application.targetFrameRate} vsync={QualitySettings.vSyncCount}");
        foreach(string scene in new[]{"Room","Street"}){
            outside=scene=="Street";
            street.SetActive(outside);
            Refresh();
            if(outside)transform.SetPositionAndRotation(streetOrigin+new Vector3(0,1.54f,-2.97f),Quaternion.Euler(2,-12,0));
            else transform.SetPositionAndRotation(new Vector3(0,1.54f,-1.96f),Quaternion.Euler(21,0,0));
            for(int run=1;run<=3;run++)
            foreach(bool balanced in new[]{false,true}){
                string mode=balanced?"Balanced":"Original";
                SetBalanced(balanced);
                for(int i=0;i<30;i++){eye.Render();yield return null;}
                long start=Stopwatch.GetTimestamp(),last=start;
                for(int i=0;i<count;i++){
                    eye.Render();
                    yield return null;
                    long now=Stopwatch.GetTimestamp();
                    samples[i]=(now-last)*1000d/Stopwatch.Frequency;
                    last=now;
                }
                double fps=count*(double)Stopwatch.Frequency/(last-start);
                System.Array.Sort(samples);
                var camera=HDCamera.GetOrCreate(eye);
                Debug.Log(System.FormattableString.Invariant($"MUC frames {scene} {mode} run={run} n={count} fps={fps:F2} p95_ms={samples[count*95/100-1]:F2} DLSSDetected={HDDynamicResolutionPlatformCapabilities.DLSSDetected} rendered={camera.actualWidth}x{camera.actualHeight}"));
                if(run!=3)continue;
                var previous=RenderTexture.active;
                RenderTexture.active=rt;
                img.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0,false);
                RenderTexture.active=previous;
                File.WriteAllBytes(Path.Combine(dir.FullName,scene+mode+".png"),img.EncodeToPNG());
            }
            if(!outside){
                var cube=roomProbe.customTexture as RenderTexture;
                Debug.Log($"MUC reflection active={roomProbe.isActiveAndEnabled} key={probeKey} weight={roomProbe.weight} distance={roomProbe.fadeDistance} mode={roomProbe.mode} size={roomProbe.cubeResolution} bounds={roomProbe.influenceVolume.boxSize}");
                uint before=cube?cube.updateCount:0;
                probeKey=-1;
                for(int i=0;i<12;i++){eye.Render();yield return null;}
                cube=roomProbe.customTexture as RenderTexture;
                uint after=cube?cube.updateCount:0;
                var faceImage=new Texture2D(128,128,TextureFormat.RGBAHalf,false);
                var prior=RenderTexture.active;
                Graphics.SetRenderTarget(cube,0,CubemapFace.PositiveZ);
                faceImage.ReadPixels(new Rect(0,0,128,128),0,0,false);
                RenderTexture.active=prior;
                var pixels=faceImage.GetPixels();
                float min=float.MaxValue,max=0;
                foreach(var pixel in pixels){min=Mathf.Min(min,pixel.grayscale);max=Mathf.Max(max,pixel.grayscale);}
                Destroy(faceImage);
                bool ok=cube&&cube.IsCreated()&&cube.width==128&&before>0&&after>before&&max>min+.001f;
                Debug.Log($"MUC cubemap min={min} max={max}");
                Debug.Log($"MUC probe ok={ok} size={(cube?cube.width:0)} updates={before}->{after}");
                if(!ok){Application.Quit(23);yield break;}
                SetBalanced(false);
                foreach(int minute in new[]{420,1125,1260}){
                    morning=minute<720;
                    minutes=lightTime=minute;
                    SetAtmosphere(minute);
                    for(int j=0;j<24;j++){eye.Render();yield return null;}
                    var old=RenderTexture.active;
                    RenderTexture.active=rt;
                    img.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0,false);
                    RenderTexture.active=old;
                    File.WriteAllBytes(Path.Combine(dir.FullName,$"Light{minute}.png"),img.EncodeToPNG());
                    Debug.Log($"MUC time {minute} sun={sun.intensity:F1} lamp={lantern.intensity:F1}");
                }
                morning=false;minutes=lightTime=1080;
            }
        }
        eye.targetTexture=null;
        rt.Release();
        Destroy(rt);
        Destroy(img);
        Application.Quit();
    }
}


