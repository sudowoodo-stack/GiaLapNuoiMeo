using System;
using System.IO;
using UnityEngine;

[Serializable]
public sealed class DaySave
{
    public int version=3,day=1,flags,minutes,lights;
    public bool morning,awake;
    public long utc;
    public CatNeeds needs=new();
    public Inventory items=new();
    public DayRhythm rhythm;
    public static long Now=>DateTimeOffset.UtcNow.ToUnixTimeSeconds();

    public float Offline(long now)
    {
        float hours=utc<=0||now<=utc?0:Mathf.Min(8,(now-utc)/3600f);
        needs.hunger=Mathf.Min(100,needs.hunger+hours*4);
        needs.hygiene=Mathf.Max(0,needs.hygiene-hours*2);
        needs.energy=Mathf.Min(100,needs.energy+hours*7);
        needs.mood=Mathf.Max(0,needs.mood-hours);
        utc=now;
        return hours;
    }

    public void Write(string path)
    {
        utc=Now;
        string temp=path+".tmp";
        using(var stream=new FileStream(temp,FileMode.Create,FileAccess.Write,FileShare.None)){
            var bytes=System.Text.Encoding.UTF8.GetBytes(JsonUtility.ToJson(this));
            stream.Write(bytes,0,bytes.Length);
            stream.Flush(true);
        }
        if(File.Exists(path))File.Replace(temp,path,path+".bak");
        else File.Move(temp,path);
    }

    public static DaySave Read(string path,HomeRules rules,out bool recovered)
    {
        recovered=false;
        bool found=false;
        foreach(var file in new[]{path,path+".bak"}){
            if(!File.Exists(file))continue;
            found=true;
            if(new FileInfo(file).Length>65536)continue;
            DaySave data;
            string json;
            try{
                json=File.ReadAllText(file);
                data=JsonUtility.FromJson<DaySave>(json);
            }
            catch(ArgumentException){continue;}
            if(data==null)continue;
            if(data.version>3)throw new NotSupportedException("Bản lưu cần phiên bản game mới hơn.");
            if(data.version!=3||data.day<1||data.day>=1000000||data.utc<=0||
                data.flags<0||data.flags>65535||(data.flags&32)!=0||
                data.minutes<0||data.minutes>255||data.lights<0||data.lights>31||
                data.needs==null||!data.needs.Valid||data.items==null||!data.items.Valid(rules))continue;
            // Unity can instantiate an omitted reference field with defaults. Inspect JSON
            // so v3 saves made before rhythm existed migrate instead of silently resetting.
            if(data.rhythm==null||!json.Contains("\"rhythm\""))data.rhythm=DayRhythm.FromLegacy(data.flags);
            if(!data.rhythm.Valid)continue;
            data.flags&=~15;
            recovered=file!=path;
            return data;
        }
        if(found)throw new InvalidDataException("Không đọc được bản lưu chính và bản dự phòng.");
        return null;
    }
}

public partial class Home
{
    string SavePath=>Path.Combine(Application.persistentDataPath,"muc-v3.json");
    bool saveReady;
    float saveAt;
    string saveMessage="";

    void LoadDay()
    {
        if(checking)return;
        try{
            var data=DaySave.Read(SavePath,rules,out bool recovered);
            if(data==null){
                int old=PlayerPrefs.GetInt("muc.day.v1",96);
                int save=PlayerPrefs.GetInt(SaveKey,(old>>6)*2048+(old&63));
                day=Mathf.Clamp(PlayerPrefs.GetInt("muc.day",save>>11),1,999999);
                int flags=PlayerPrefs.GetInt("muc.flags",save&2047);
                rhythm=DayRhythm.FromLegacy(flags&15);
                worldFlags=flags&65503&~15;morning=(flags&32)!=0;outingMinutes=(flags>>16)&255;
                if(Has(11))items.Buy(rules,22);
                if(Has(12))items.Buy(rules,23);
            }else{
                if(recovered){
                    // Keep the good backup intact when replacing an unreadable primary.
                    if(File.Exists(SavePath))File.Move(SavePath,SavePath+"."+Guid.NewGuid().ToString("N")+".bad");
                    saveMessage="Đã khôi phục bản lưu dự phòng.";
                }
                float hours=data.Offline(DaySave.Now);
                if(hours>=.25f&&!recovered)saveMessage=$"Mực đã nghỉ {hours:0.#} giờ khi bạn vắng nhà.";
                day=data.day;worldFlags=data.flags;rhythm=data.rhythm;morning=data.morning;morningAwake=morning&&data.awake;
                outingMinutes=data.minutes;Lighting=data.lights;needs=data.needs;items=data.items;
            }
            saveReady=true;
            ResetCatLife();
            SaveDay();
        }catch(Exception ex) when (ex is IOException or InvalidDataException or UnauthorizedAccessException or NotSupportedException){
            saveReady=false;
            saveMessage="Tạm ngưng ghi để bảo vệ bản lưu. "+ex.Message;
            Debug.LogWarning(saveMessage);
        }
    }

    bool SaveDay()
    {
        if(!saveReady||checking||Guest||!enabled||jumping||active>=0)return false;
        saveAt=Time.unscaledTime+60;
        try{
            new DaySave{day=day,flags=worldFlags,rhythm=rhythm,minutes=outingMinutes,lights=Lighting,
                morning=morning,awake=morningAwake,needs=needs,items=items}.Write(SavePath);
            return true;
        }catch(Exception ex) when (ex is IOException or UnauthorizedAccessException or NotSupportedException){
            saveMessage="Không ghi được tiến độ. Kiểm tra dung lượng và quyền ghi.";
            Say(saveMessage,8);
            Debug.LogWarning(ex.Message);
            return false;
        }
    }
    void OnApplicationPause(bool pausedNow){if(pausedNow)SaveDay();}
    void OnApplicationQuit()=>SaveDay();
}
