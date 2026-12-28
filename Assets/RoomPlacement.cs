using UnityEngine;

public sealed class RoomPlacement : MonoBehaviour
{
    [SerializeField] Transform[] slots;
    [SerializeField] Transform[] items;
    [SerializeField] bool applyOnAwake = true;

    void Awake()
    {
        BindDefaults();
        if (applyOnAwake) Apply();
    }

    void BindDefaults()
    {
        if ((slots == null || slots.Length == 0) && (items == null || items.Length == 0))
        {
            var children = GetComponentsInChildren<Transform>(true);
            var foundSlots = new System.Collections.Generic.List<Transform>();
            var foundItems = new System.Collections.Generic.List<Transform>();
            foreach (var child in children) { if (child == transform) continue; if (child.name.StartsWith("Slot_")) foundSlots.Add(child); else if (child.name.StartsWith("Item_")) foundItems.Add(child); }
            slots = foundSlots.ToArray(); items = foundItems.ToArray();
        }
    }

    public void Apply()
    {
        BindDefaults();
        if (slots == null || items == null) return;
        int count = Mathf.Min(slots.Length, items.Length);
        for (int i = 0; i < count; i++)
        {
            if (slots[i] == null || items[i] == null) continue;
            items[i].SetPositionAndRotation(slots[i].position, slots[i].rotation);
            items[i].localScale = slots[i].lossyScale;
        }
    }
}
