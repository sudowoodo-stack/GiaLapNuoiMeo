using System.Collections.Generic;
using UnityEngine;

public partial class Home
{
    bool help;
    Texture2D portrait;
    void OpenBag(bool show){
        reading=show;journalOpen=false;
        Time.timeScale=reading&&!Online?0:1;
        SetCursor(!reading);
    }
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

    public static string Direction(Vector3 local){
        float angle=Mathf.Atan2(local.x,local.z)*Mathf.Rad2Deg;
        if(Mathf.Abs(angle)>150)return "Quay lại";
        if(Mathf.Abs(angle)>22)return angle>0?"Quay sang phải":"Quay sang trái";
        return "Phía trước";
    }

    void Guide(){
        int id=NextGoal();
        if(onboardingStep<3 && !outside){ id=onboardingStep switch { 0=>Recall, 1=>0, _=>1 }; }
        string where=!outside&&id==LetChoose?"V   Để Mực tự quyết":"Tab   Chọn ý định";
        int index=outside?id-21:id;
        if(id!=LetChoose&&index>=0&&index<(outside?stops.Length:targets.Length)){
            Vector3 target=outside?streetOrigin+stops[index]:targets[index];
            var delta=target-transform.position;
            float distance=new Vector2(delta.x,delta.z).magnitude;
            Vector3 local=Quaternion.Inverse(Quaternion.Euler(0,transform.eulerAngles.y,0))*delta;
            where=focus==id?"Đúng vị trí":id==0&&Roaming?"F   Gọi Mực lại gần":
                distance<1.4f&&Direction(local)=="Phía trước"?(delta.y<0?"Nhìn xuống một chút":"Ngẩng lên một chút"):
                $"{Direction(local)}    ·    {distance:0.0} m";
        }
        Panel(26,135,391,184,Ink);
        Label(46,145,350,26,"GỢI Ý    /    F1 để đóng",15,Honey);
        Label(46,174,350,32,where,19,Mint);
        Label(46,210,350,67,GoalHint(id),16,Ivory);
        Label(46,278,350,29,"WASD   Di chuyển      Chuột phải   Nhìn gần",15,Mint);
    }

    void DrawBag(float w){
        if(!portrait)portrait=Resources.Load<Texture2D>("MucPortrait");
        float width=Mathf.Min(w-48,1010),x=(w-width)/2,r=x+408,right=x+width-30;
        Panel(x,108,width,666,new(.06f,.135f,.144f,.99f),24);
        Label(x+28,128,480,45,"Một ngày cùng Mực",30,Ivory);
        Label(x+28,176,360,24,$"NGÀY {day:00}     /     {PlayerName}     /     {(int)minutes/60:00}:{(int)minutes%60:00}",16,Mint);
        Label(right-310,131,310,44,HomeRules.Money(Budget),27,Honey,TextAnchor.MiddleRight);
        Label(right-310,175,310,25,"Ngân sách còn lại",15,Ivory,TextAnchor.MiddleRight);
        if(portrait)GUI.DrawTexture(new Rect(x+28,223,350,217),portrait,ScaleMode.ScaleAndCrop,true,0,Color.white,0,14);
        Label(x+28,448,350,30,"CHỌN Ý ĐỊNH",17,Honey);
        for(int i=0;i<6;i++){
            var intent=(Intent)i;
            var rect=new Rect(x+28+180*(i%2),484+65*(i/2),170,57);
            bool selected=chosen==intent;
            int left=rhythm.Left(intent);
            bool hover=rect.Contains(Event.current.mousePosition);
            Panel(rect.x,rect.y,rect.width,rect.height,selected?Mint:hover?new(.16f,.32f,.32f):new(.096f,.195f,.201f));
            Label(rect.x+3,rect.y+3,164,26,DayRhythm.Name(intent),17,selected?Ink:Ivory,TextAnchor.MiddleCenter);
            string cost=left==0?"Hết lượt hôm nay":$"{DayRhythm.Cost(intent)} phút  ·  Còn {left} lượt";
            Label(rect.x,rect.y+28,170,24,cost,14,selected?Ink:Mint,TextAnchor.MiddleCenter);
            if(GUI.Button(rect,"",GUIStyle.none))SelectIntent(intent);
        }
        void Row(int i,string name,string value,string detail){
            float y=223+113*i;
            Panel(r,y,right-r,101,new(.096f,.195f,.201f),14);
            Label(r+19,y+11,220,35,name,21,Ivory);
            Label(right-210,y+11,190,35,value,18,Mint,TextAnchor.MiddleRight);
            Label(r+19,y+47,right-r-38,41,detail,16,new(.82f,.875f,.85f));
        }
        Row(0,"Hạt cá hồi",$"{items.salmon} / 12 phần","Tự dùng khi cho ăn. Hết cá hồi vẫn có hạt thường.");
        Row(1,"Cam tươi",HasOrange?"1 quả":"Chưa có","Ăn trên ghế gỗ bên hồ cá trước khi hết ngày.");
        Row(2,"Bóng chuông",items.ball?"Đã sở hữu":"Bóng thường","Nhấn T khi Mực ngồi. Bóng chuông giúp Mực vui hơn.");
        Row(3,"Đệm nằm",items.mat?"Đã đặt cạnh giường":"Chưa có","Khi mệt, Mực tự tìm chỗ ngủ trên đệm.");
        Panel(x+28,685,width-56,1,new(.22f,.37f,.37f),0);
        Label(x+28,699,355,31,$"GỢI Ý TÙY CHỌN   ·   {items.stamps} dấu",16,Honey);
        Label(x+28,732,365,27,items.Plan(day),16,Ivory);
        Label(r,699,right-r,31,"TIẾP THEO",16,Honey);
        Label(r,732,right-r,27,Next(),16,Ivory);
    }
    void OnGUI(){
        if(!paused&&!reading&&Event.current.type!=EventType.Repaint)return;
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
            if(journalOpen)DrawJournal(w);else DrawBag(w);
            var page=new Rect(w/2-248,825,236,46);
            var close=new Rect(w/2+12,825,236,46);
            Panel(page.x,page.y,236,46,Mint);
            Panel(close.x,close.y,236,46,Ivory);
            Label(page.x,page.y,236,46,journalOpen?"J     Túi đồ":"J     Nhật ký",17,Ink,TextAnchor.MiddleCenter);
            Label(close.x,close.y,236,46,"Tab  /  Esc     Đóng",17,Ink,TextAnchor.MiddleCenter);
            if(GUI.Button(page,"",GUIStyle.none))journalOpen=!journalOpen;
            if(GUI.Button(close,"",GUIStyle.none))OpenBag(false);
        }else if(paused)DrawMenu(w);
        else if(!hide&&!observing&&active>=0&&careCue)DrawCareBeat(w);
        else if(!hide&&active<0){
            Panel(26,26,391,98,Ink);
            Label(46,38,354,28,$"NGÀY {day:00}     /     {(int)minutes/60:00}:{(int)minutes%60:00}     ·     "+HomeRules.Money(Budget),16,Honey);
            Label(46,69,354,43,hunting?$"Săn chuột vải    ·    {catches} / 3    ·    F dừng":Next(),19,Ivory);
            CatPanel(w-329);
            float yPlan=paired?330:280;
            Panel(w-329,yPlan,303,77,Ink);
            Label(w-309,yPlan+5,268,30,$"GỢI Ý TÙY CHỌN   ·   {items.stamps} dấu",14,Honey);
            Label(w-309,yPlan+34,270,36,items.Plan(day),15,Ivory);
            if(paired){
                Panel(w-329,280,303,40,Ink);
                Label(w-310,280,268,40,"2 / 2    ·    "+PlayerName+" và "+(partner.female?"Linh":"An"),16,Mint);
            }
            if(outside&&AtShop(transform.position)){
                Panel(26,135,391,90,Ink);
                void Price(float y,string title,bool have,int price){
                    bool shortfall=Budget<price;
                    string cost=have?"Đã mua":shortfall?"Thiếu "+HomeRules.Money(price-Budget):HomeRules.Money(price);
                    Label(46,y,354,34,title,18,Ivory);
                    Label(206,y,194,34,cost,17,have?Mint:shortfall?Honey:Ivory,TextAnchor.MiddleRight);
                }
                Price(145,"1    Bóng chuông",items.ball,rules.ballPrice);
                Price(180,"2    Đệm nằm",items.mat,rules.matPrice);
            }else if(help)Guide();
            Panel(w/2-4,446,8,8,Ink,4);Panel(w/2-2,448,4,4,Ivory,2);
            if(!outside&&!hunting)Prompt(620,"R   Ngủ sớm     ·     V   Để Mực tự quyết");
            if(focus>=0){
                string prompt="E   "+Verb(focus);
                if(focus==0&&AwakeCat)prompt+="     ·     Q   Chạm chân     ·     B   Lau lông     ·     T   Chơi bóng";
                if(focus==6&&morning)prompt+="     ·     Q   Xuống tầng 1";
                Prompt(672,prompt);
            }
            if(Time.time<noticeUntil){
                float width=Mathf.Min(w-72,730);
                float height=Mathf.Max(54,Font(18,TextAnchor.MiddleCenter).CalcHeight(new GUIContent(note),width-44)+28);
                Panel((w-width)/2,817-height,width,height,Ink);
                Label((w-width)/2+22,817-height,width-44,height,note,18,Honey,TextAnchor.MiddleCenter);
            }
            Prompt(836,(outside?"Sảnh tầng 1":"F   Gọi Mực     C   Cúi     G   Thả chuột vải")+"     ·     Tab   Ý định     F1   Hướng dẫn     H   Ẩn     Esc   Menu");
        }
        if(fade>0){
            Panel(0,0,w,900,new Color(.045f,.06f,.069f,fade),0);
            if(fade>.95f&&active is 5 or 6)Center(430,active==5?"Một đêm yên tĩnh":"08:00    /    Văn phòng     •     18:00    /    Về nhà",25);
        }
    }
}
