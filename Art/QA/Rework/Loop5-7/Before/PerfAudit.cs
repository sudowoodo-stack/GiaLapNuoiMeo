using UnityEngine;
using System.Collections;
using Stopwatch=System.Diagnostics.Stopwatch;
using UnityEngine.Profiling;
public sealed class PerfAudit:MonoBehaviour {}
public partial class Home {
    IEnumerator AuditPerformance(){
        var dir=System.IO.Directory.CreateDirectory("Art/QA/Perf").FullName;
        var sw=Stopwatch.StartNew();
        for(int i=0;i<120;i++){eye.Render();yield return null;}
        long before=Profiler.GetTotalAllocatedMemoryLong();
        var samples=new float[120];long last=sw.ElapsedTicks;
        for(int i=0;i<samples.Length;i++){eye.Render();yield return null;long now=sw.ElapsedTicks;samples[i]=(now-last)*1000f/Stopwatch.Frequency;last=now;}
        System.Array.Sort(samples);
        string report=$"MUC perf fps={1000/Mathf.Max(.01f,samples[60]):F2} p95_ms={samples[114]:F2} alloc={Profiler.GetTotalAllocatedMemoryLong()} delta={Profiler.GetTotalAllocatedMemoryLong()-before} renderers={FindObjectsByType<Renderer>(FindObjectsSortMode.None).Length} probe={(roomCube?roomCube.width:0)}";
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir,"Loop19.txt"),report);
        Debug.Log(report);Application.Quit();
    }
}
