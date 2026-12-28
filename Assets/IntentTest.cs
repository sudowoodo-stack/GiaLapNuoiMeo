using System.Collections;
using System.IO;
using UnityEngine;

public partial class Home
{
    IEnumerator CheckIntents()
    {
        void Fail(string reason){
            Debug.LogError("MUC intents failed "+reason);
            Application.Quit(31);
        }
        var results=new CatNeeds[3];
        var routes=new[]{new[]{4,0,1,2,3,5},new[]{4,9,4,5},new[]{5}};
        var names=new[]{"care","neglect","early"};
        var wishes=new[]{Intent.Comfort,Intent.Free,Intent.Rest};
        for(int n=0;n<routes.Length;n++){
            string name=names[n];
            morning=true;day=1;morningAwake=exerciseCat=false;
            needs=new CatNeeds();items=new Inventory();rhythm=new DayRhythm();
            worldFlags=outingMinutes=0;
            ResetCatLife();Refresh();
            foreach(int id in routes[n]){
                if(!Available(id)){Fail($"{name} unavailable {id}");yield break;}
                if(id==5){
                    RequestAction(5);
                    yield return null;
                    if(active>=0||day!=1){Fail($"{name} skipped confirmation");yield break;}
                }
                exerciseCat=id==1;
                RequestAction(id);
                yield return null;
                if(active!=id){Fail($"{name} requested {id} active={active}");yield break;}
                float until=Time.realtimeSinceStartup+45;
                while(active>=0||id==1&&(!rhythm.ate||rhythm.bowl||Roaming)){
                    if(Time.realtimeSinceStartup>=until){Fail($"{name} timeout {id} active={active} ate={rhythm.ate} bowl={rhythm.bowl}");yield break;}
                    yield return null;
                }
                exerciseCat=false;
                yield return null;
                Debug.Log($"MUC intent={name} action={id} day={day} clock={minutes} ate={rhythm.ate}");
            }
            if(day!=2||!morning||minutes!=420||!needs.Valid||rhythm.morningWish!=wishes[n]){
                Fail(name+" morning "+rhythm.morningWish);yield break;
            }
            CatNeeds RoundTrip(){
                string path=Path.Combine(Application.temporaryCachePath,"muc-qa-"+System.Guid.NewGuid().ToString("N")+".json");
                var save=new DaySave{day=day,morning=morning,awake=morningAwake,flags=worldFlags,
                    minutes=outingMinutes,lights=Lighting,needs=needs,items=items,rhythm=rhythm};
                try{
                    save.Write(path);
                    var loaded=DaySave.Read(path,rules,out bool recovered);
                    if(recovered||loaded==null||JsonUtility.ToJson(loaded)!=JsonUtility.ToJson(save))
                        throw new InvalidDataException("save mismatch");
                    return loaded.needs;
                }finally{
                    File.Delete(path);
                    File.Delete(path+".tmp");
                }
            }
            try{results[n]=RoundTrip();}
            catch(System.Exception ex){Fail(name+" "+ex);yield break;}
            Debug.Log($"MUC result={name} hunger={needs.hunger} mood={needs.mood} hygiene={needs.hygiene} wish={rhythm.morningWish} save=True");
        }
        var care=results[0];
        for(int i=1;i<results.Length;i++){
            var other=results[i];
            if(care.hunger>=other.hunger||care.mood<=other.mood||care.hygiene<=other.hygiene){
                Fail("care vs "+names[i]);yield break;
            }
        }
        if(results[1].mood==results[2].mood){Fail("neglect vs early");yield break;}
        morning=false;ResetCatLife();Refresh();
        foreach(var id in new[]{Discover,TakeBreak,LetChoose}){
            var intent=Purpose(id,AwakeCat).Value;
            int left=rhythm.Left(intent);
            float before=minutes;
            RequestAction(id);
            if(rhythm.Left(intent)!=left-1||minutes!=before+DayRhythm.Cost(intent)){
                Fail("choice "+intent);yield break;
            }
        }
        Debug.Log("MUC intents True");
        Application.Quit(0);
    }
}
