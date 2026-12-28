using UnityEngine;

public enum CatTemperament { Calm, Playful, Curious, Social, Shy }

[System.Serializable]
public sealed class CatPersonality
{
    [SerializeField] CatTemperament temperament = CatTemperament.Curious;
    [Range(0,1)] public float sociability = .58f;
    [Range(0,1)] public float curiosity = .62f;
    [Range(0,1)] public float playfulness = .55f;
    [Range(0,1)] public float foodPreference = .5f;

    public CatTemperament Temperament => temperament;
    public void Normalize()
    {
        sociability = Mathf.Clamp01(sociability); curiosity = Mathf.Clamp01(curiosity);
        playfulness = Mathf.Clamp01(playfulness); foodPreference = Mathf.Clamp01(foodPreference);
    }
    public float RoomInterest(int spotIndex)
    {
        // Stable hidden preference map. Keeps route deterministic across save/load.
        float zone = (spotIndex % 4) / 3f;
        return Mathf.Clamp01(curiosity * zone + sociability * (1f-zone));
    }
    // Default profile keeps the original day-cycle behavior. A strongly playful cat
    // can still override the evening mood threshold.
    public bool LikesPlay(float mood) => playfulness + mood * .0025f >= .78f;
    public bool ApproachesPlayer(float mood) => sociability + mood * .002f >= .62f;
}
