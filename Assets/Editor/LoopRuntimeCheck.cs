#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;

static class LoopRuntimeCheck
{
    [MenuItem("Tools/QA/Check Loops 1-3")]
    static void Check()
    {
        var go = new GameObject("loop-check");
        var generator = go.AddComponent<EventGenerator>();
        generator.GenerateWeek();
        Debug.Assert(generator.Events.Count == 7, "EventGenerator must produce 7 events");
        Object.DestroyImmediate(go);
        var root = new GameObject("placement-check");
        var slot = new GameObject("Slot_Test").transform;
        var item = new GameObject("Item_Test").transform;
        slot.SetParent(root.transform); item.SetParent(root.transform);
        slot.position = new Vector3(1.25f, .5f, -.75f);
        var placement = root.AddComponent<RoomPlacement>();
        placement.Apply();
        Debug.Assert(Vector3.Distance(item.position, slot.position) < .001f, "RoomPlacement did not apply slot");
        Object.DestroyImmediate(root);
        Debug.Log("Loops 1-3 check passed");
    }
}
#endif
