using UnityEngine;

public enum Intent { Comfort, Play, Explore, Eat, Rest, Free }

[System.Serializable]
public sealed class DayRhythm
{
    static readonly (string name, int minutes, int limit)[] choices={
        ("An ủi",8,4), ("Chơi",12,6), ("Khám phá",20,3),
        ("Ăn",5,4), ("Nghỉ",25,2), ("Để Mực tự quyết",15,4)
    };
    public int elapsed;
    public int[] uses=new int[choices.Length];
    public bool bowl,water,clean,salmon,ate;
    public Intent morningWish=Intent.Free;

    public static string Name(Intent intent)=>choices[(int)intent].name;
    public static int Cost(Intent intent)=>choices[(int)intent].minutes;
    public int Left(Intent intent)=>choices[(int)intent].limit-uses[(int)intent];
    public bool Valid {
        get {
            if(elapsed is <0 or >1440 || (uint)morningWish>=choices.Length ||
               uses==null || uses.Length!=choices.Length || salmon&&!bowl)return false;
            for(int i=0;i<uses.Length;i++)
                if(uses[i]<0||uses[i]>choices[i].limit)return false;
            return true;
        }
    }

    // Legacy bit 1 means a filled bowl waiting for Mực. Preserve it across migration.
    public static DayRhythm FromLegacy(int flags){
        var day=new DayRhythm{bowl=(flags&2)!=0,water=(flags&4)!=0,clean=(flags&8)!=0};
        for(int i=0;i<4;i++)if((flags&(1<<i))!=0)day.elapsed+=5;
        if((flags&1)!=0)day.uses[(int)Intent.Comfort]=1;
        if(day.bowl)day.uses[(int)Intent.Eat]=1;
        return day;
    }

    public bool TrySpend(Intent intent){
        if(Left(intent)<=0)return false;
        uses[(int)intent]++;
        elapsed+=Cost(intent);
        return true;
    }

    public bool Offer(Inventory items){
        if(bowl||!TrySpend(Intent.Eat))return false;
        bowl=true;
        salmon=items.salmon>0;
        if(salmon)items.salmon--;
        return true;
    }

    public bool Eat(CatNeeds cat){
        if(!bowl)return false;
        bowl=false;
        cat.hunger=Mathf.Max(0,cat.hunger-(salmon?74:54));
        cat.mood=Mathf.Min(100,cat.mood+(salmon?9:2));
        if(!ate)cat.bond=Mathf.Min(100,cat.bond+3);
        ate=true;salmon=false;
        return true;
    }

    public DayRhythm Overnight(CatNeeds cat,bool skippedShift){
        // Time asleep includes the skipped shift. An untouched portion is available once overnight.
        cat.hunger=Mathf.Min(100,cat.hunger+(skippedShift?37:18));
        if(bowl)Eat(cat);
        cat.hygiene=Mathf.Max(0,cat.hygiene-(clean?5:14));
        cat.energy=water?96:84;
        cat.mood=Mathf.Clamp(cat.mood+(ate?3:-6)+(water?2:-3)-(skippedShift?3:0),0,100);
        var wish=cat.hunger>=74?Intent.Eat:uses[(int)Intent.Comfort]>0?Intent.Comfort:
            uses[(int)Intent.Play]>0?Intent.Play:uses[(int)Intent.Explore]>0?Intent.Explore:
            skippedShift||uses[(int)Intent.Rest]>0?Intent.Rest:Intent.Free;
        return new DayRhythm{morningWish=wish};
    }
}
