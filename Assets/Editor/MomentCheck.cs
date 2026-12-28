using System;
using System.IO;
using UnityEditor;
using UnityEngine;

public static class MomentCheck
{
    public static void Run()
    {
        var root = Path.Combine(Path.GetTempPath(), "MucMoment-" + Guid.NewGuid().ToString("N"));
        var go = new GameObject("MomentCheckCamera");
        var camera = go.AddComponent<Camera>();
        camera.targetTexture = new RenderTexture(64, 36, 24, RenderTextureFormat.ARGB32);
        var capture = go.AddComponent<MomentCapture>();
        capture.outputDirectory = root;
        var json = capture.Capture("check", camera);
        if (!File.Exists(json) || !File.Exists(Path.Combine(root, "check.png")))
            throw new InvalidOperationException("MomentCapture did not write JSON and PNG");
        Debug.Log("MUC moment check passed");
        UnityEngine.Object.DestroyImmediate(go);
        Directory.Delete(root, true);
    }
}
