using UnityEngine;

public partial class Home
{
    EventGenerator loopEvents;
    int loopEventDay;
    void InitLoopRuntime()
    {
        loopEvents = GetComponent<EventGenerator>() ?? gameObject.AddComponent<EventGenerator>();
        loopEvents.Telemetry += OnLoopTelemetry;
        loopEventDay = 0;
    }
    void TickLoopRuntime()
    {
        if (loopEvents == null) return;
        if (loopEventDay != day) { loopEvents.GenerateWeek(day); loopEventDay = day; }
        loopEvents.TryEmit(day, Mathf.FloorToInt(minutes));
    }
    void OnLoopTelemetry(TelemetryEvent e)
    {
        if (checking) { Debug.Log($"MUC event {e.payload} day={e.day} minute={e.minute}"); return; }
        Say("Mực vừa tạo một khoảnh khắc bất ngờ.", 3);
    }
}
