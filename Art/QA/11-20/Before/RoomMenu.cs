using UnityEngine;
using System.Net;
using System.Net.Sockets;
using System.Linq;
using System.Security.Cryptography;

public partial class Home
{
    public Texture2D faces;
    string localIP="";
    bool playedBefore;
    void Menu(bool open){
        paused=open;reading=false;
        if(!open){playedBefore=true;status="";focus=-1;if(!checking)PlayerPrefs.Save();}
        Time.timeScale=open&&!Online?0:1;
        SetCursor(!open);
    }
    void CreateRoom(){
        var bytes=new byte[16];
        using(var random=RandomNumberGenerator.Create())random.GetBytes(bytes);
        try{
            localIP=string.Join("   ",Dns.GetHostAddresses(Dns.GetHostName()).Where(ip=>ip.AddressFamily==AddressFamily.InterNetwork&&!IPAddress.IsLoopback(ip)).Take(3));
        }catch(SocketException){localIP="";}
        StartRoom(true,System.BitConverter.ToString(bytes).Replace("-",""));
    }

    void DrawMenu(float w){
        var ink=new Color(.075f,.132f,.136f);
        var paper=new Color(.99f,.943f,.86f);
        var soft=new Color(.73f,.82f,.8f);
        var amber=new Color(.98f,.738f,.451f);
        float width=Mathf.Min(604,w-36),x=(w-width)*.5f,s=width/604;
        var panel=new Color(.16f,.228f,.23f);
        void Fill(Rect r,Color c){
            GUI.color=c;GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;
        }
        void Label(Rect r,string title,int size,Color color,bool middle=false){
            var style=new GUIStyle(GUI.skin.label){fontSize=size,fontStyle=size>=23?FontStyle.Bold:FontStyle.Normal,
                alignment=middle?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft,wordWrap=true};
            style.normal.textColor=color;GUI.Label(r,title,style);
        }
        bool Button(Rect r,string title,bool main=false){
            bool hover=r.Contains(Event.current.mousePosition);
            Fill(r,main?(hover?paper:amber):hover?new Color(.26f,.36f,.35f):panel);
            Label(r,title,19,main?ink:paper,true);
            return GUI.Button(r,"",GUIStyle.none);
        }
        void Person(bool girl,float px){
            var r=new Rect(px,154,251,105);
            bool picked=girl==female;
            Fill(r,picked?paper:panel);
            GUI.DrawTextureWithTexCoords(new Rect(px+9,163,87,87),faces,girl?new Rect(.729f,.17f,.27f,.61f):new Rect(.015f,.39f,.265f,.60f));
            Label(new Rect(px+106,170,141,35),girl?"Trần Linh":"Nguyễn An",21,picked?ink:paper);
            Label(new Rect(px+106,206,141,33),girl?"Họa sĩ 3D":"Lập trình viên",16,picked?ink:soft);
            if(picked)Fill(new Rect(px,255,251,4),amber);
            if(!performing&&GUI.Button(r,"",GUIStyle.none))ChooseCharacter(girl);
        }
        Fill(new Rect(0,0,w,900),new Color(.025f,.05f,.05f,.54f));
        var old=GUI.matrix;
        GUI.matrix=old*Matrix4x4.TRS(new Vector3(x,(900-788*s)*.5f,0),Quaternion.identity,new Vector3(s,s,1));
        Fill(new Rect(0,0,604,788),ink);
        Label(new Rect(42,25,510,59),"Mực",43,paper);
        Label(new Rect(43,88,510,42),paired?"HAI NGƯỜI    /    Thời gian vẫn trôi":"CHỌN NHÂN VẬT    /    Phòng trọ 30 m²",17,amber);
        Person(false,44);Person(true,309);
        if(link==null||paired){
            if(Button(new Rect(44,283,516,55),paired||playedBefore?"Tiếp tục":"Chơi một mình",true))Menu(false);
            if(Event.current.type==EventType.KeyDown&&GUI.GetNameOfFocusedControl()==""){
                if(Event.current.keyCode==KeyCode.Return)Menu(false);
                if(!performing&&Event.current.keyCode==KeyCode.LeftArrow)ChooseCharacter(false);
                if(!performing&&Event.current.keyCode==KeyCode.RightArrow)ChooseCharacter(true);
            }
        }
        if(link==null){
            Label(new Rect(44,354,515,37),"CHƠI HAI NGƯỜI     /     TCP 27841",16,amber);
            var field=new GUIStyle(GUI.skin.textField){fontSize=18,alignment=TextAnchor.MiddleLeft,padding=new RectOffset(11,9,0,0)};
            Label(new Rect(44,396,112,43),"IP chủ phòng",16,soft);
            GUI.SetNextControlName("ip");address=GUI.TextField(new Rect(166,396,394,43),address,15,field);
            Label(new Rect(44,451,112,43),"Mã phòng",16,soft);
            GUI.SetNextControlName("code");roomCode=GUI.TextField(new Rect(166,451,394,43),roomCode,32,field);
            if(Button(new Rect(44,513,251,50),"Tạo phòng"))CreateRoom();
            if(Button(new Rect(309,513,251,50),"Vào phòng"))StartRoom(false,roomCode);
            Label(new Rect(44,573,516,61),!saveReady&&saveMessage.Length>0?saveMessage:status.Length==0?"Dùng chung ngày và ngân sách của chủ phòng. Tiến độ chơi riêng của khách được giữ lại.":status,16,status.Length==0?soft:amber);
        }else if(!paired){
            Label(new Rect(44,278,516,52),hosting?"Đang chờ bạn chơi":"Đang kết nối…",26,amber);
            if(hosting){
                Label(new Rect(44,342,516,58),"IP nội bộ     "+localIP,17,soft);
                Label(new Rect(44,400,516,41),roomCode,20,paper);
                if(Button(new Rect(44,460,516,48),"Sao chép mã phòng",true))GUIUtility.systemCopyBuffer=roomCode;
                Label(new Rect(44,514,516,60),"Gửi riêng mã và IP cho bạn chơi. Qua Internet, dùng VPN riêng hoặc chuyển tiếp TCP 27841.",16,soft);
            }
            if(Button(new Rect(44,578,516,47),"Hủy kết nối"))LeaveRoom("Đã hủy kết nối.");
        }else{
            Label(new Rect(44,360,516,59),(hosting?"Chủ phòng":"Khách")+"    /    Đang chơi cùng "+(partner.female?"Linh":"An"),23,paper);
            Label(new Rect(44,424,516,72),"Cùng chăm Mực, đi phố và chuyển ngày. Mỗi lần một người tương tác.",18,soft);
            if(!performing&&Button(new Rect(44,516,516,48),hosting?"Đóng phòng":"Rời phòng"))LeaveRoom("Đã rời phòng.");
        }
        Fill(new Rect(44,644,516,1),panel);
        void Volume(float x,string label,string key,ref float volume){
            Label(new Rect(x,651,240,29),label+"   "+Mathf.RoundToInt(volume*100)+"%",16,soft);
            float next=GUI.HorizontalSlider(new Rect(x,688,243,24),volume,0,1);
            if(Mathf.Approximately(next,volume))return;
            volume=next;ApplyMix();
            if(!checking)PlayerPrefs.SetFloat(key,volume);
        }
        Volume(44,"Nhạc","muc.music",ref musicLevel);
        Volume(309,"Hiệu ứng","muc.effects",ref effectsLevel);
        if(Button(new Rect(44,722,516,44),"Thoát trò chơi"))Application.Quit();
        GUI.matrix=old;
    }
}
