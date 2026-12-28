using System;
using System.IO;
using UnityEngine;

public static class SaveCheck
{
    static void Require(bool valid,string test)
    {
        if(!valid)throw new InvalidOperationException("DaySave • "+test);
    }

    public static void Run(HomeRules rules)
    {
        var dir=Directory.CreateDirectory(Path.Combine(Path.GetTempPath(),"Muc-"+Guid.NewGuid().ToString("N")));
        string path=Path.Combine(dir.FullName,"day.json");
        try{
            Require(DaySave.Read(path,rules,out bool recovered)==null&&!recovered,"missing");
            for(int bits=0;bits<16;bits++){
                File.WriteAllText(path,"{\"version\":3,\"day\":7,\"flags\":"+(128|bits)+",\"utc\":"+DaySave.Now+
                    ",\"needs\":"+JsonUtility.ToJson(new CatNeeds())+",\"items\":"+JsonUtility.ToJson(new Inventory())+"}");
                var migrated=DaySave.Read(path,rules,out recovered);
                var rhythm=migrated.rhythm;
                int count=(bits&1)+((bits>>1)&1)+((bits>>2)&1)+((bits>>3)&1);
                Require(!recovered&&migrated.flags==128&&rhythm.elapsed==5*count&&rhythm.bowl==((bits&2)!=0)&&
                    rhythm.water==((bits&4)!=0)&&rhythm.clean==((bits&8)!=0),"legacy flags "+bits);
            }
            var save=new DaySave{
                day=7,flags=128,minutes=12,lights=19,morning=true,awake=true,
                rhythm=new DayRhythm{elapsed=10,bowl=true,water=true},
                needs=new CatNeeds{bond=43,hunger=61},items=new Inventory{ball=true,salmon=2,stamps=4,errands=1,catches=2}
            };
            save.Write(path);
            var loaded=DaySave.Read(path,rules,out recovered);
            Require(!recovered&&loaded!=null&&loaded.utc>0&&JsonUtility.ToJson(loaded)==JsonUtility.ToJson(save),"round trip");
            foreach(int delta in new[]{-3600,5400,86400}){
                var copy=JsonUtility.FromJson<DaySave>(JsonUtility.ToJson(loaded));
                float hours=copy.Offline(copy.utc+delta);
                Require(hours==Mathf.Clamp(delta/3600f,0,8)&&copy.needs.Valid&&copy.needs.bond==43,"offline "+delta);
                Require(copy.needs.hunger==61+hours*4&&copy.Offline(loaded.utc+delta)==0,"offline applied once");
            }

            save.day=8;
            save.Write(path);
            Require(DaySave.Read(path,rules,out recovered)?.day==8&&!recovered,"overwrite");
            Require(File.Exists(path+".bak"),"backup missing");
            save.rhythm.elapsed=-1;
            File.WriteAllText(path,JsonUtility.ToJson(save));
            loaded=DaySave.Read(path,rules,out recovered);
            Require(recovered&&loaded?.day==7&&loaded.rhythm.elapsed==10,"invalid rhythm recovery");
            save.rhythm.elapsed=10;
            save.version=4;
            string future=JsonUtility.ToJson(save);
            File.WriteAllText(path,future);
            try{
                DaySave.Read(path,rules,out _);
                throw new InvalidOperationException("DaySave accepted a future version");
            }catch(NotSupportedException){}
            Require(File.ReadAllText(path)==future,"future save changed");

            File.WriteAllText(path,"{");
            loaded=DaySave.Read(path,rules,out recovered);
            Require(recovered&&loaded?.day==7&&loaded.needs.bond==43&&loaded.items.salmon==2,"recover backup");
            File.Delete(path+".bak");
            File.WriteAllText(path,"{");
            try{
                DaySave.Read(path,rules,out _);
                throw new InvalidOperationException("DaySave accepted corrupt data");
            }catch(InvalidDataException){}
            Debug.Log("MUC DaySave checks passed");
        }finally{
            File.Delete(path);
            File.Delete(path+".bak");
            File.Delete(path+".tmp");
            dir.Delete();
        }
    }
}
