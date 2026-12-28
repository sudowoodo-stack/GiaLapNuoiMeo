using System;
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

public partial class Home
{
    const int PairPort=27841;
    const int PairProtocol=8;
    const int Recall=-2;
    PairLink link;
    bool hosting,paired,observing,performing,pending;
    Camera proxy;
    float sendAt,lastCall=-2,requestedAt;
    Vector3 origin;
    Vector2 heading;
    Partner partner;
    Partner nextAction;
    string roomCode="",address="",status="";
    bool Online=>link!=null&&link.Connected;
    bool Guest=>link!=null&&!hosting;
    Camera ActionEye=>observing?proxy:eye;

    [Serializable] sealed class Partner
    {
        public int protocol,kind,id,day,flags,minutes,lights,visit,tap;
        public string role;
        public CatNeeds needs;
        public Inventory items;
        public DayRhythm rhythm;
        public CatState state;
        public bool hunting;
        public Vector3 prey;
        public Vector3 p,cat;
        public float yaw,pitch,turn,stride,gait,bend,standing;
        public bool female,street,morning,walking,busy,awake,jump;
        public float leap,turnHead;
    }

    int Lighting {
        get {
            int bits=0;
            for(int i=0;i<3;i++)if(lamps[i].enabled)bits|=1<<i;
            for(int i=0;i<2;i++)if(closed[i])bits|=8<<i;
            return bits;
        }
        set {
            for(int i=0;i<3;i++)lamps[i].enabled=(value&(1<<i))!=0;
            for(int i=0;i<2;i++){
                closed[i]=(value&(8<<i))!=0;
                targets[15+i].x=(i==0?-1:1)*(closed[i]?.18f:1.48f);
                for(int k=i;k<4;k+=2)curtains[k].localScale=Vector3.Scale(openScale[k],new Vector3(closed[i]?3.18f:1,1,1));
            }
        }
    }

    void StartRoom(bool host,string code,int port=PairPort){
        if(link!=null||active>=0)return;
        if(!host&&!checking&&!SaveDay()){
            status=jumping?"Chờ Mực tiếp đất rồi vào phòng.":"Chưa thể vào phòng. "+saveMessage;
            return;
        }
        hosting=host;status="";roomCode=code.Trim();
        link=host?PairLink.Host(port,roomCode,checking):PairLink.Join(address.Trim(),port,roomCode);
        Application.runInBackground=true;
        if(!proxy){
            proxy=new GameObject("Partner view").AddComponent<Camera>();
            proxy.enabled=false;
        }
        sendAt=0;lastCall=-2;
    }
    void LeaveRoom(string reason){
        bool restore=Guest&&paired;
        if(restore)StopAllCoroutines();
        link?.Dispose();link=null;
        paired=pending=false;partner=nextAction=null;roomCode="";status=reason;
        HideCompanion();
        if(restore&&!checking){
            // Never copy a host's progress into the guest's save.
            Time.timeScale=1;enabled=false;
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
            return;
        }
        if(!checking){
            if(!performing)Menu(true);
            Say(reason);
        }
    }

    Partner Pose(int kind=0,int id=0){
        bool locked=performing&&!observing&&(origin.x>100)==outside;
        var data=new Partner{protocol=PairProtocol,role=hosting?"host":"guest",kind=kind,id=id,tap=tapSent,female=female,p=locked?origin:transform.position,
            yaw=locked?heading.x:yaw,pitch=locked?heading.y:pitch,street=outside,busy=performing};
        if(hosting){
            data.hunting=hunting;data.prey=prey;
            data.items=items;data.rhythm=rhythm;data.needs=needs;data.state=state;
            data.day=day;data.flags=worldFlags;data.minutes=outingMinutes;data.lights=Lighting;data.morning=morning;
            data.awake=morningAwake;data.jump=jumping;data.leap=Mathf.Clamp01((hop-1.12f)/.432f);data.turnHead=headTurn;
            data.cat=cat.position;data.turn=cat.eulerAngles.y;data.walking=Roaming;
            data.stride=stride;data.gait=gait;data.visit=visit;data.bend=bend;data.standing=standing;
        }
        return data;
    }
    bool SendPair(Partner data)=>link!=null&&link.Send(JsonUtility.ToJson(data));

    void SyncHome(Partner data){
        if(hunting!=data.hunting||data.hunting&&prey!=data.prey){
            hunting=data.hunting;prey=data.prey;ShowLure(hunting,prey);
        }
        if(!data.busy&&!performing&&paired&&data.items.stamps>items.stamps)
            Say($"Cả hai đã hoàn thành việc phụ   ·   {data.items.stamps} dấu");
        bool busy=performing||data.busy;
        if(busy&&active is not (1 or 2))return;
        bool inventoryChanged=items.spent!=data.items.spent||items.salmon!=data.items.salmon||items.mat!=data.items.mat||items.ball!=data.items.ball;
        bool rhythmChanged=rhythm.elapsed!=data.rhythm.elapsed||rhythm.bowl!=data.rhythm.bowl||
            rhythm.water!=data.rhythm.water||rhythm.clean!=data.rhythm.clean;
        if(!busy){items=data.items;rhythm=data.rhythm;}
        bool moved=outside!=data.street;
        if(!busy&&(rhythmChanged||inventoryChanged||!paired||moved||day!=data.day||morning!=data.morning||morningAwake!=data.awake||worldFlags!=data.flags||outingMinutes!=data.minutes||Lighting!=data.lights)){
            bool reset=!paired||morning!=data.morning||day!=data.day;
            day=data.day;morning=data.morning;morningAwake=data.awake;worldFlags=data.flags;outingMinutes=data.minutes;
            if(reset)ResetCatLife();
            outside=data.street;street.SetActive(outside);Lighting=data.lights;
            Refresh();
        }
        if(!paired||moved){
            var p=data.p;p.y=female?1.49f:1.59f;
            transform.position=outside?streetOrigin+new Vector3(0,p.y,-2.97f):new(0,p.y,-1.96f);
            foreach(var offset in new[]{Vector3.right,-Vector3.right,Vector3.forward,-Vector3.forward}){
                if(!Clear(p+offset*.88f))continue;
                transform.position=p+offset*.88f;break;
            }
            yaw=data.yaw;pitch=data.pitch;transform.rotation=Quaternion.Euler(pitch,yaw,0);
        }
        needs=data.needs;state=data.state;
        jumping=data.jump;headTurn=data.turnHead;
        if(!AwakeCat)return;
        bool snap=!paired||Roaming!=data.walking||Vector3.Distance(cat.position,data.cat)>.6f;
        float mix=snap?1:.72f;
        cat.SetPositionAndRotation(Vector3.Lerp(cat.position,data.cat,mix),Quaternion.Slerp(cat.rotation,Quaternion.Euler(0,data.turn,0),mix));
        if(Roaming!=data.walking){walker.gameObject.SetActive(data.walking);cat.gameObject.SetActive(!data.walking);}
        if(visit==2&&bend>0&&data.bend==0)ResetWater(rhythm.water);
        stride=data.stride;gait=data.gait;visit=data.visit;bend=data.bend;standing=data.standing;
        if(Roaming){
            if(jumping){PoseLeap(data.leap);return;}
            walker.SetPositionAndRotation(cat.position,cat.rotation);WalkPose();
            if(visit==2&&bend>0)WaterLevel(.116f,new Vector3(.036f,0,0),Time.time,.49f*bend);
        }
        ShadowPose();
        targets[0]=Roaming?walkHead.position:cat.position+cat.forward*.105f+Vector3.up*.376f;
    }
    bool Allowed(Partner data){
        int id=data.id;
        if(data.busy||jumping||performing||active>=0||outside!=data.street||!Clear(data.p))return false;
        if(id==Recall)return !outside&&Time.unscaledTime-lastCall>1;
        if(id==5)return Available(5);
        if(hunting||BlockReason(id)!=null)return false;
        if(id is LetChoose or Discover or TakeBreak)return !outside;
        if(id==Toss)return !outside&&AwakeCat;
        if(outside){
            if(id is 26 or 27)return AtShop(data.p)&&StreetAvailable(id);
            if(id<21||id>25||!StreetAvailable(id))return false;
        }else{
            if(id==20)id=6;
            else if(id is 11 or 17 or 18){if(!AwakeCat||id==18&&needs.energy<12)return false;id=0;}
            else if(id<0||id>=targets.Length)return false;
            if(!Available(id))return false;
        }
        Vector3 d=(outside?streetOrigin+stops[id-21]:targets[id])-data.p;
        float range=outside?(id==24?2.4f:1.85f):id==13?1.95f:id is 4 or 15 or 16?1.85f:1.45f;
        return d.x*d.x+d.z*d.z<=(range+.06f)*(range+.06f)
            &&Vector3.Dot(Quaternion.Euler(data.pitch,data.yaw,0)*Vector3.forward,d.normalized)>.71f;
    }
    void RequestAction(int id){
        if(jumping||performing||pending||active>=0)return;
        if(id==5){
            if(!ConfirmSleep())return;
        }else sleepUntil=0;
        if(hunting&&id!=Recall&&id!=5){Say("Mực đang đuổi mồi. Nhấn F để gọi về.");return;}
        string reason=BlockReason(id);
        if(reason!=null){Say(reason);return;}
        if(id is LetChoose or Discover or TakeBreak){
            if(outside)return;
            if(Guest){requestedAt=Time.unscaledTime;pending=SendPair(Pose(1,id));}
            else LeadCat(id);
            return;
        }
        if(id==Toss){
            if(Guest){requestedAt=Time.unscaledTime;pending=SendPair(Pose(1,Toss));}
            else if(!TossMouse(transform.position,transform.forward))Say("Nhìn xuống khoảng sàn trống cách bạn 1–4 m, xa Mực.");
            return;
        }
        if(id==Recall){
            if(outside||Time.unscaledTime-lastCall<1)return;
            lastCall=Time.unscaledTime;
        }
        if(id>=20&&!StreetAvailable(id)){
            Say(id==22&&items.salmon>9?"Túi đã đầy. Hãy dùng bớt hạt.":"Không đủ tiền hôm nay.");
            return;
        }
        if(id is 11 or 17 or 18 && (!AwakeCat||Roaming))return;
        if(id is >=0 and <=10&&!Available(id))return;
        if(!paired){
            if(id==Recall)CallCat();else StartCoroutine(Interact(id));
        }else if(hosting){
            if(id==Recall){CallCat();return;}
            if(SendPair(Pose(2,id)))StartCoroutine(Both(id,false));
        }else{
            requestedAt=Time.unscaledTime;
            pending=SendPair(Pose(1,id));
        }
    }
    IEnumerator Both(int id,bool remote){
        performing=true;pending=false;
        origin=transform.position;heading=new(yaw,pitch);
        string label=id==11?"Chạm chân Mực":id==20?"Ra phố":Verb(id);
        observing=remote&&id!=20&&id!=21&&id!=5&&id!=6;
        if(observing){
            proxy.transform.SetPositionAndRotation(partner.p,Quaternion.Euler(partner.pitch,partner.yaw,0));
            proxy.fieldOfView=64;
        }
        yield return Interact(id);
        if(remote&&partner!=null)Say((partner.female?"Linh":"An")+"  ·  "+label,2);
        if(!hosting&&(id is 5 or 6 or 20 or 21))transform.position+=Vector3.right*.81f;
        observing=performing=false;sendAt=0;
    }

    static bool Valid(Partner p){
        if(p==null||p.protocol!=PairProtocol||(p.role!="host"&&p.role!="guest")||p.tap<0||p.tap>18||!(p.prey.sqrMagnitude<16)||
           p.kind<0||p.kind>4||!(Mathf.Abs(p.yaw)<1000000&&Mathf.Abs(p.pitch)<=90))return false;
        Vector3 pos=p.street?p.p-streetOrigin:p.p;
        return Mathf.Abs(pos.x)<10&&Mathf.Abs(pos.z)<6&&pos.y>=0&&pos.y<=3&&p.day>=0&&p.day<1000000
            &&p.flags>=0&&p.flags<=65535&&p.minutes>=0&&p.minutes<=255&&p.lights>=0&&p.lights<32
            &&p.cat.sqrMagnitude<20&&Mathf.Abs(p.turn)<=361&&Mathf.Abs(p.stride)<1e8f
            &&p.gait>=0&&p.gait<=1&&p.bend>=0&&p.bend<=1&&p.standing>=0&&p.standing<=1
            &&p.leap>=0&&p.leap<=1&&Mathf.Abs(p.turnHead)<=33&&p.visit>=-1&&p.visit<=8&&p.id>=Recall&&p.id<=TakeBreak;
    }
    void TickPair(){
        if(link==null)return;
        if(link.Error!=null){LeaveRoom(link.Error);return;}
        if(!Online)return;
        if(!performing&&nextAction!=null){
            partner=nextAction;
            nextAction=null;
            StartCoroutine(Both(partner.id,partner.kind==2));
        }
        if(pending&&Time.unscaledTime-requestedAt>5){pending=false;Say("Chủ phòng chưa phản hồi. Hãy thử lại.");}
        if((hosting||paired)&&Time.unscaledTime>=sendAt){
            SendPair(Pose());sendAt=Time.unscaledTime+.05f;
        }
        while(link.TryRead(out string message)){
            Partner data;
            try{data=JsonUtility.FromJson<Partner>(message);}
            catch(ArgumentException){LeaveRoom("Dữ liệu phòng không hợp lệ.");return;}
            if(!Valid(data)||(!hosting&&(data.day==0||data.rhythm==null||!data.rhythm.Valid||data.items==null||!data.items.Valid(rules)||data.needs==null||!data.needs.Valid||(uint)data.state>(uint)CatState.Follow))){LeaveRoom("Bản game không tương thích.");return;}
            // Host receives guest snapshots. Guest receives host snapshots.
            if(data.role==(hosting?"host":"guest")||(hosting?data.kind>1:data.kind==1)){LeaveRoom("Vai trò phòng không hợp lệ.");return;}
            if(data.kind==0){

                if(!paired&&data.busy)continue;
                partner=data;
                // Validate the first press against the host's animation clock.
                if(hosting&&observing&&data.busy&&data.tap>0&&data.tap==active+1)PressCare();
                if(!hosting)SyncHome(data);
                if(!paired){
                    // Guest state already belongs to the host. Restore it even if the reply fails.
                    paired=true;
                    if(!hosting&&!SendPair(Pose())){LeaveRoom("Không gửi được vị trí.");return;}
                    Menu(false);
                    Say("Đã vào phòng cùng "+(data.female?"Linh":"An")+".");
                }
            }else if(hosting&&data.kind==1&&paired){
                if(!Allowed(data)){if(checking)Debug.Log("PAIR rejected "+data.id);SendPair(Pose(4));continue;}
                partner=data;
                if(data.id is LetChoose or Discover or TakeBreak){
                    LeadCat(data.id);SendPair(Pose(4,data.id));sendAt=0;continue;
                }
                if(data.id==Toss){
                    bool accepted=TossMouse(data.p,Quaternion.Euler(data.pitch,data.yaw,0)*Vector3.forward);
                    SendPair(Pose(4,accepted?Toss:0));continue;
                }
                if(data.id==Recall){CallCat(data.p);lastCall=Time.unscaledTime;SendPair(Pose(4,Recall));continue;}
                if(SendPair(Pose(3,data.id)))StartCoroutine(Both(data.id,true));
            }else if(!hosting&&data.kind==4){
                pending=false;
                if(data.id is LetChoose or Discover or TakeBreak){
                    chosen=null;Say(DayRhythm.Name(Purpose(data.id,AwakeCat).Value)+" cùng Mực.");continue;
                }
                Say(data.id==Recall?"Mực nghe tiếng gọi.":data.id==Toss?"Mực đang đuổi chuột vải.":"Chưa thể làm việc đó. Hãy thử lại.");
            }else if(!hosting&&paired&&data.kind is 2 or 3&&data.id is >=0 and <=18 or >=20 and <=27){
                if(performing){
                    if(nextAction!=null){LeaveRoom("Phòng mất đồng bộ. Vui lòng kết nối lại.");return;}
                    nextAction=data;
                }else{
                    partner=data;
                    StartCoroutine(Both(data.id,data.kind==2));
                }
            }
        }
        if(!paired)return;
        bool visible=!riding&&partner.street==outside&&(transform.position-partner.p).sqrMagnitude>.22f;
        if(visible)ShowCompanion(partner.female,new Vector3(partner.p.x,0,partner.p.z),partner.yaw,partner.pitch,partner.p.y<1.15f,observing?active:-1);
        else HideCompanion();
    }
}



