using System;
using System.IO;
using UnityEngine;

/// Captures a lightweight, reproducible moment record beside QA renders.
public sealed class MomentCapture : MonoBehaviour
{
    [Serializable] public struct Metadata { public string id, scene, utc; public int width, height; public float time; }
    public string outputDirectory = "Art/QA/Moments";
    public string Capture(string id, Camera source)
    {
        if (source == null) throw new ArgumentNullException(nameof(source));
        var dir = Directory.CreateDirectory(outputDirectory);
        var data = new Metadata { id = string.IsNullOrEmpty(id) ? "moment" : id, scene = source.gameObject.scene.name, utc = DateTime.UtcNow.ToString("O"), width = Mathf.Max(1, source.pixelWidth), height = Mathf.Max(1, source.pixelHeight), time = Time.time };
        var previous = source.targetTexture;
        var render = RenderTexture.GetTemporary(data.width, data.height, 24, RenderTextureFormat.ARGB32);
        var image = new Texture2D(data.width, data.height, TextureFormat.RGB24, false);
        try {
            source.targetTexture = render;
            source.Render();
            var old = RenderTexture.active;
            RenderTexture.active = render;
            image.ReadPixels(new Rect(0, 0, data.width, data.height), 0, 0, false);
            image.Apply(false, false);
            RenderTexture.active = old;
            File.WriteAllBytes(Path.Combine(dir.FullName, data.id + ".png"), image.EncodeToPNG());
        } finally {
            source.targetTexture = previous;
            RenderTexture.ReleaseTemporary(render);
            Destroy(image);
        }
        var path = Path.Combine(dir.FullName, data.id + ".json");
        File.WriteAllText(path, JsonUtility.ToJson(data, true));
        return path;
    }
}
