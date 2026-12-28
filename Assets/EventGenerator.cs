using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public struct TelemetryEvent
{
    public string name;
    public int day;
    public int minute;
    public string source;
    public string payload;
    public TelemetryEvent(string name, int day, int minute, string source, string payload)
    { this.name=name; this.day=day; this.minute=minute; this.source=source; this.payload=payload; }
}

[Serializable]
public struct ScheduledCatEvent
{
    public int day;
    public int minute;
    public string id;
    public string kind;
    public string payload;
}

public sealed class EventGenerator : MonoBehaviour
{
    [SerializeField] int seed = 1337;
    [SerializeField] List<ScheduledCatEvent> events = new();
    int lastEmissionKey = -1;
    public event Action<TelemetryEvent> Telemetry;
    public IReadOnlyList<ScheduledCatEvent> Events => events;
    void Awake() { GenerateWeek(); }

    public void GenerateWeek(int firstDay = 1)
    {
        events.Clear();
        var random = new System.Random(seed);
        string[] kinds = { "playful", "hungry", "sleepy", "curious", "comfort" };
        for (int i = 0; i < 7; i++)
        {
            int day = firstDay + i;
            int minute = 420 + random.Next(0, 900);
            events.Add(new ScheduledCatEvent { day=day, minute=minute, id=$"day{day:D2}-cat", kind=kinds[random.Next(kinds.Length)], payload="daily" });
        }
    }

    public bool TryEmit(int day, int minute)
    {
        if (events.Count == 0 || day > events[events.Count - 1].day) GenerateWeek(day);
        for (int i = 0; i < events.Count; i++)
            if (events[i].day == day && events[i].minute == minute)
            { int key = day * 1440 + minute; if (key == lastEmissionKey) return false; lastEmissionKey = key; var e = new TelemetryEvent("cat_event_triggered", day, minute, "EventGenerator", events[i].id); Telemetry?.Invoke(e); WriteLocal(e); return true; }
        return false;
    }

    void WriteLocal(TelemetryEvent e)
    {
        try { System.IO.File.AppendAllText(System.IO.Path.Combine(Application.persistentDataPath, "telemetry.local.jsonl"), JsonUtility.ToJson(e) + "\n"); }
        catch (System.IO.IOException) { }
    }
}
