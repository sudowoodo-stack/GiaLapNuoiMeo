using UnityEngine;

public enum CatState { Rest, Sleep, AskFood, Play, Explore, Eat, Drink, Follow }

[System.Serializable]
public sealed class CatNeeds
{
    public float hunger=35, hygiene=82, energy=79, mood=70, bond=0;
    public bool CanFeed(bool morning,bool filled)=>!filled&&(!morning||hunger>=74);
    public int Level=>Mathf.Min(5,1+(int)bond/20);
    public string Title=>Level switch{1=>"Làm quen",2=>"Quấn quýt",3=>"Tin cậy",4=>"Bạn thân",_=>"Người nhà"};
    public bool Valid => hunger>=0 && hunger<=100 && hygiene>=0 && hygiene<=100 &&
        energy>=0 && energy<=100 && mood>=0 && mood<=100 && bond>=0 && bond<=100;
    static float Limit(float value) => Mathf.Clamp(value,0,100);

    public void Tick(float seconds,bool asleep,bool moving)
    {
        hunger=Limit(hunger+seconds*.054f);
        hygiene=Limit(hygiene-seconds*.033f);
        energy=Limit(energy+seconds*(asleep?1.65f:moving?-.137f:-.046f));
        mood=Limit(mood-seconds*(hunger>80||hygiene<25?.122f:.022f));
    }

    public const int Bedtime=20*60+30;
    public CatState Choose(bool fed,float minutes=1080)
    {
        if(hunger>=74) return fed?CatState.Eat:CatState.AskFood;
        if(energy<=16) return CatState.Sleep;
        if(minutes>=Bedtime) return energy<90?CatState.Sleep:CatState.Explore;
        bool morning=minutes>=420&&minutes<720;
        if(energy>=35&&mood<(morning?84:53)) return CatState.Play;
        return CatState.Explore;
    }

    public void Care(int action)
    {
        switch(action){
            case 0: mood+=12;bond+=2;break;
            case 1: hunger-=54;bond+=3;break;
            case 2: mood+=5;break;
            case 3: hygiene+=31;bond+=2;break;
            case 5: energy=96;hunger+=18;hygiene-=8;break;
            case 6: hunger+=19;energy+=12;mood-=7;break;
            case 11: mood+=9;bond+=2;break;
            case 17: hygiene+=42;mood+=5;bond+=2;break;
            case 18: energy-=12;mood+=24;bond+=4;break;
        }
        hunger=Limit(hunger);hygiene=Limit(hygiene);energy=Limit(energy);
        mood=Limit(mood);bond=Limit(bond);
    }
}
