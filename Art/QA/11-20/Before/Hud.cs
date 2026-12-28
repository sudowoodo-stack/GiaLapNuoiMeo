using System.Collections.Generic;
using UnityEngine;

public partial class Home
{
    bool help;
    static readonly Color Ink=new(.046f,.107f,.112f,.92f),Ivory=new(1,.963f,.885f),
        Mint=new(.51f,.874f,.779f),Honey=new(1,.763f,.423f);
    readonly Dictionary<(int,TextAnchor),GUIStyle> fonts=new();

    static void Panel(float x,float y,float width,float height,Color color,float radius=10){
        GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,color,0,radius);
    }

    GUIStyle Font(int size,TextAnchor align){
        if(!fonts.TryGetValue((size,align),out var style)){
            style=new GUIStyle(GUI.skin.label){fontSize=size,alignment=align,wordWrap=true,padding=new RectOffset()};
            fonts[(size,align)]=style;
        }
        return style;
    }

    void Label(float x,float y,float width,float height,string text,int size,Color color,TextAnchor align=TextAnchor.MiddleLeft){
        var style=Font(size,align);
        style.normal.textColor=color;
        GUI.Label(new Rect(x,y,width,height),text,style);
    }

    string MoodLabel()=>jumping?"Đang nhảy":!AwakeCat?"Ngủ trên giường":state switch{
        CatState.AskFood=>"Đòi ăn",CatState.Sleep=>"Đang ngủ",CatState.Play=>"Nô đùa",
        CatState.Eat=>"Tới bát hạt",CatState.Drink=>"Tới bát nước",
        CatState.Follow=>"Đến bên bạn",CatState.Explore=>"Đi dạo",_=>"Nghỉ ngơi"};

    void CatPanel(float x){
        Panel(x,26,303,244,Ink);
        Label(x+20,37,125,32,"MỰC",19,Honey);
        Label(x+116,37,167,32,MoodLabel(),16,Ivory,TextAnchor.MiddleRight);
        void Bar(int k,string title,float value){
            float y=85+31*k;
            var color=value<25?Honey:Mint;
            Label(x+20,y-10,110,28,title,15,Ivory);
            Panel(x+127,y,116,8,new(.22f,.3f,.302f),4);
            if(value>0)Panel(x+127,y,Mathf.Max(2,value*1.16f),8,color,4);
            Label(x+245,y-10,38,28,Mathf.RoundToInt(value).ToString(),15,color,TextAnchor.MiddleRight);
        }
        Bar(0,"Độ no",100-needs.hunger);Bar(1,"Vệ sinh",needs.hygiene);
        Bar(2,"Năng lượng",needs.energy);Bar(3,"Tâm trạng",needs.mood);Bar(4,"Thân thiết",needs.bond);
        Label(x+20,226,265,30,$"Cấp {needs.Level}    /    {needs.Title}",16,Honey);
    }

    void OnGUI(){
        if(!paused&&Event.current.type!=EventType.Repaint)return;
        float scale=Mathf.Max(.1f,Mathf.Min(Screen.height/900f,Screen.width/960f));
        float w=Screen.width/scale;
        GUI.matrix=Matrix4x4.TRS(new Vector3(0,(Screen.height-900*scale)*.5f,0),Quaternion.identity,new Vector3(scale,scale,1));
        void Center(float y,string msg,int size=18)=>Label(12,y,w-24,42,msg,size,Ivory,TextAnchor.MiddleCenter);
        void Prompt(float y,string msg){
            float width=Mathf.Clamp(Font(18,TextAnchor.MiddleCenter).CalcSize(new GUIContent(msg)).x+56,244,w-60);
            Panel((w-width)*.5f,y,width,42,Ink);
            Center(y,msg);
        }
        if(reading){
            Panel(0,0,w,900,new Color(.018f,.039f,.046f,.91f),0);
            DrawJournal(w);
            Center(22,InventoryText+"    ·    "+HomeRules.Money(Budget));
            Center(804,$"Ngày {day}   /   {(int)minutes/60:00}:{(int)minutes%60:00}     ·     "+(!outside&&Available(5)?"Có thể đi ngủ":Next()));
            Center(848,"Tab hoặc Esc    Đóng nhật ký",15);
        }else if(paused)DrawMenu(w);
        else if(!hide&&active<0){
            Panel(26,26,391,98,Ink);
            Label(46,38,354,28,$"NGÀY {day:00}     /     {(int)minutes/60:00}:{(int)minutes%60:00}     ·     "+HomeRules.Money(Budget),16,Honey);
            Label(46,69,354,43,Next(),19,Ivory);
            CatPanel(w-329);
            if(paired){
                Panel(w-329,280,303,40,Ink);
                Label(w-310,280,268,40,"2 / 2    ·    "+PlayerName+" và "+(partner.female?"Linh":"An"),16,Mint);
            }
            if(outside&&AtShop(transform.position)){
                Panel(26,135,391,90,Ink);
                Label(46,145,360,34,"1    Bóng chuông    ·    "+(items.ball?"Đã mua":HomeRules.Money(rules.ballPrice)),18,Ivory);
                Label(46,180,360,34,"2    Đệm nằm    ·    "+(items.mat?"Đã mua":HomeRules.Money(rules.matPrice)),18,Ivory);
            }else if(help){
                Panel(26,135,391,188,Ink);
                Label(46,146,350,29,"BẮT ĐẦU    /    F1 để đóng",15,Honey);
                Label(46,183,350,125,outside?
                    "Đi về quầy bên trái để mua đồ.\nDùng 1 hoặc 2 khi đứng sát quầy.\nTab mở túi. Về sảnh nhấn E lên tầng 5.":
                    "WASD di chuyển, chuột để nhìn.\nF gọi Mực. C cúi xuống gần mèo.\nNhìn Mực rồi nhấn E, Q, B hoặc T.\nChăm đủ bốn việc để kết thúc ngày.\nF2 đổi DLSS. F3 đổi mức đồ họa.",17,Ivory);
            }
            Panel(w/2-4,446,8,8,Ink,4);Panel(w/2-2,448,4,4,Ivory,2);
            if(focus>=0){
                string prompt="E   "+Verb(focus);
                if(focus==0&&AwakeCat)prompt+="     ·     Q   Chạm chân     ·     B   Tắm khô     ·     T   Chơi bóng";
                if(focus==6&&morning)prompt+="     ·     Q   Xuống tầng 1";
                Prompt(672,prompt);
            }
            if(Time.time<noticeUntil){
                float width=Mathf.Min(w-72,730);
                float height=Mathf.Max(54,Font(18,TextAnchor.MiddleCenter).CalcHeight(new GUIContent(note),width-44)+28);
                Panel((w-width)/2,817-height,width,height,Ink);
                Label((w-width)/2+22,817-height,width-44,height,note,18,Honey,TextAnchor.MiddleCenter);
            }
            Prompt(836,(outside?"Sảnh tầng 1":"F   Gọi Mực     C   Cúi")+"     ·     Tab   Túi đồ     F1   Hướng dẫn     H   Ẩn     Esc   Menu");
        }
        if(fade>0){
            Panel(0,0,w,900,new Color(.045f,.06f,.069f,fade),0);
            if(fade>.95f&&active is 5 or 6)Center(430,active==5?"Một đêm yên tĩnh":"08:00    /    Văn phòng     •     18:00    /    Về nhà",25);
        }
    }
}
