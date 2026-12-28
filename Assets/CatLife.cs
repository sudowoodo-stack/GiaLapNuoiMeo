using System.Linq;
using UnityEngine;

public partial class Home
{
    public Transform walker,contactShadow;
    public bool Roaming=>walker.gameObject.activeSelf;
    bool AwakeCat=>!morning||morningAwake;
    CatNeeds needs=new CatNeeds();
    CatState state;
    float askAgain;
    bool exerciseCat;
    void ApplyCare(int id){
        if(id==0&&!AwakeCat)return;
        int prior=needs.Level;
        bool premium=id==1&&rhythm.salmon;
        if(!Guest){
            needs.Care(id);
            items.Reward(needs,id);
            if(careHit){
                needs.bond=Mathf.Min(100,needs.bond+1);
                needs.mood=Mathf.Min(100,needs.mood+3);
            }
            if(premium)ShowItems();
        }
        if(id is 0 or 11 or 17 or 18 && !Roaming)state=CatState.Rest;
        if(needs.Level>prior){Say($"Thân thiết cấp {needs.Level} · {needs.Title}");return;}
        if(observing)return;
        if(careHit&&!Guest){Say("Đúng nhịp   ·   +1 thân thiết     +3 tâm trạng");return;}
        switch(id){
            case 17: Say("Lông Mực sạch rồi. Mực rúc vào khăn.");break;
            case 18: Say("Mực đã bắt được bóng! Mực vui hơn nhưng hơi mệt.");break;
            case 1: Say(premium?"Mực có một phần hạt cá hồi.":"Bát đã đầy. Mực có thể ăn ngay.");break;
            case 3: Say("Khay cát sạch rồi. Vệ sinh của Mực tăng.");break;
        }
    }
    void Decide(){
        state=needs.Choose(rhythm.bowl,minutes);
        switch(state){
            case CatState.Sleep:
                if(items.mat&&(cat.position-spots[2]).sqrMagnitude>.05f){
                    CatTrip(0,spots[2]);
                    break;
                }
                restTime=18;
                break;
            case CatState.AskFood:
                if(Time.time>=askAgain){
                    askAgain=Time.time+35;
                    Play("Mrrp");Say("Mực đói rồi. Đổ hạt vào bát cạnh tường nhé.");
                }
                CatTrip(0,spots[11]);
                break;
            case CatState.Eat:
                CatTrip(1,new(-1.45f,FloorY,targets[1].z));
                break;
            case CatState.Play:
                CatTrip(0,spots[Random.Range(0,spots.Length)]);
                pace=.79f;
                break;
            default: Wander();break;
        }
    }
    Transform walkHead,walkTail,back;
    SkinnedMeshRenderer walkFace;
    int walkBlink,walkEar;
    Vector3 neckBase,backBase,walkScale;
    float standing;
    Quaternion neckRot,brushRot,backRot;
    readonly (SkinnedMeshRenderer mesh,Quaternion rest,int lift)[] paws=new (SkinnedMeshRenderer,Quaternion,int)[4];
    Vector3 destination,corner;
    float restTime,visitTime,stride,gait,bend,headTurn,pace;
    int visit,lastVisit;
    const float FloorY=.014f;
    Vector3 AnFeet=>new(transform.position.x,FloorY,transform.position.z);

    bool morningAwake,jumping;
    float wakeClock,hop;
    Vector3 jumpLanding;
    void WakeUp(){
        if(!jumping){
            float wakeAfter=rules.wakeSeconds*(rhythm.morningWish==Intent.Rest?1.5f:rhythm.morningWish==Intent.Eat?.5f:1);
            if(morningAwake||active>=0||performing||(!waitingCall&&(wakeClock+=Time.deltaTime)<wakeAfter))return;
            homeFeet=AnFeet;
            jumpLanding=new(-.34f,FloorY,1.1f);
            if(BlockedByPlayer(new(-.91f,FloorY,1.4f),jumpLanding))jumpLanding.z=1.89f;
            if(BlockedByPlayer(new(-.91f,FloorY,1.4f),jumpLanding))return;
            morningAwake=jumping=true;
            hop=0;nap.gameObject.SetActive(false);
            walker.gameObject.SetActive(true);
            standing=1;gait=bend=stride=0;
            Play("Mrrp",.25f);
        }
        hop+=Time.deltaTime;
        var pillow=new Vector3(-1.44f,.579f,1.49f);
        var edge=new Vector3(-.93f,.577f,Mathf.Lerp(pillow.z,jumpLanding.z,.54f));
        float step=Ease(hop,.1f,.94f);
        float leap=Mathf.Clamp01((hop-1.12f)/.432f);
        var p=Vector3.Lerp(Vector3.Lerp(pillow,edge,step),jumpLanding,leap);
        p.y+=4.905f*.432f*.432f*leap*(1-leap);
        var facing=Quaternion.LookRotation(Vector3.ProjectOnPlane(jumpLanding-edge,Vector3.up));
        cat.SetPositionAndRotation(p,facing);
        gait=Mathf.Clamp01(Mathf.Sin(step*Mathf.PI));stride=step*12.3f;
        PoseLeap(leap);
        if(leap<1)return;
        jumping=false;gait=visitTime=bend=headTurn=0;visit=0;
        Play("Rug",.2f);ShadowPose();
        if(waitingCall){waitingCall=false;CallCat(caller);}
        else if(rhythm.bowl)CatTrip(1,new(-1.45f,FloorY,targets[1].z));
        else if(needs.hunger>=74||rhythm.morningWish==Intent.Play)Decide();
        else if(rhythm.morningWish==Intent.Comfort || needs.personality.ApproachesPlayer(needs.mood))CallCat();
        else if(rhythm.morningWish==Intent.Explore)CatTrip(8,new(-1.1f,FloorY,-.22f));
        else CatTrip(0,new(.14f,FloorY,.38f));
    }
    void PoseLeap(float u){
        float air=Mathf.Sin(u*Mathf.PI);
        walker.SetPositionAndRotation(cat.position,cat.rotation*Quaternion.Euler((u*50-10)*air,0,0));
        contactShadow.gameObject.SetActive(false);
        WalkPose();
        for(int i=0;i<4;i++)paws[i].mesh.transform.localRotation*=Quaternion.AngleAxis((i<2?-40:34)*air,Vector3.right);
    }

    void InitCatLife(){
        InitCatUX();
        var parts=walker.GetComponentsInChildren<Transform>(true);
        Transform Part(string n)=>parts.First(p=>p.name==n);
        walkHead=Part("Head");walkTail=Part("Tail");back=Part("Body");
        neckBase=walkHead.localPosition;backBase=back.localPosition;walkScale=walker.localScale;
        neckRot=walkHead.localRotation;brushRot=walkTail.localRotation;backRot=back.localRotation;
        walkFace=walkHead.GetComponent<SkinnedMeshRenderer>();
        walkBlink=Shape(walkFace,"Blink");walkEar=Shape(walkFace,"EarFlick");
        string[] names={"FrontL","FrontR","RearL","RearR"};
        for(int i=0;i<4;i++){
            var p=Part(names[i]);
            var mesh=p.GetComponent<SkinnedMeshRenderer>();
            paws[i]=(mesh,p.localRotation,Shape(mesh,"Lift"));
        }
        ActionCompleted+=ApplyCare;
        ActionCompleted+=DailyActivity;
        ResetCatLife();
    }
    void DailyActivity(int id){
        if(Guest||id==0&&!AwakeCat)return;
        if(items.Complete(day,id,needs))Say($"Hoàn thành việc phụ   ·   +2 thân thiết   ·   {items.stamps} dấu",5);
    }
    void ResetCatLife(){
        walker.gameObject.SetActive(false);
        cat.gameObject.SetActive(AwakeCat);
        cat.SetPositionAndRotation(Vector3.up*FloorY,Quaternion.Euler(0,180,0));
        state=AwakeCat?CatState.Rest:CatState.Sleep;
        visit=lastVisit=0;restTime=7;visitTime=bend=gait=stride=headTurn=0;
        standing=0;homeFeet=AnFeet;waitingCall=false;
        ShadowPose();
    }
    void ShadowPose(){
        contactShadow.gameObject.SetActive(AwakeCat);
        if(!AwakeCat)return;
        Vector3 p=cat.position;
        float carpet=Mathf.Clamp01((.87f-Mathf.Abs(p.x))*20)*Mathf.Clamp01((1.115f-Mathf.Abs(p.z+.18f))*20);
        contactShadow.SetPositionAndRotation(new(p.x,.015f,p.z),cat.rotation*Quaternion.Euler(90,0,0));
        contactShadow.localScale=new Vector3(.57f,Roaming?.82f:.59f,1);
        cat.position=new(p.x,.001f+.013f*carpet,p.z);
        if(Roaming)walker.position=cat.position;
    }
    // Shared rest spots and turning points around the bed, chairs and bowls.
    static readonly Vector3[] spots={
        new(-.37f,FloorY,1.69f),new(.44f,FloorY,2.24f),new(.52f,FloorY,1.23f),
        new(-.31f,FloorY,.66f),new(.98f,FloorY,.38f),new(.20f,FloorY,.09f),
        new(-.45f,FloorY,-.26f),new(-1.09f,FloorY,-.21f),new(1.24f,FloorY,-.35f),
        new(-.33f,FloorY,-.93f),new(.52f,FloorY,-.79f),new(-1.12f,FloorY,-1.25f),
        new(-.98f,FloorY,-1.95f),new(.04f,FloorY,-1.67f),new(.94f,FloorY,-1.42f),
        new(1.12f,FloorY,-2.29f),new(.34f,FloorY,-2.27f)
    };
    readonly float[] routes=new float[spots.Length];
    readonly Vector3[] firstStep=new Vector3[spots.Length];
    Vector3 homeFeet;
    static bool PassesPerson(Vector3 a,Vector3 b,Vector3 person){
        person.y=FloorY;
        var delta=b-a;
        float along=Vector3.Dot(person-a,delta);
        if(along<=0)return false; // Allow moving away from a player already close.
        var closest=a+delta*Mathf.Min(1,along/delta.sqrMagnitude);
        return (closest-person).sqrMagnitude<.405f*.405f;
    }
    bool BlockedByPlayer(Vector3 a,Vector3 b)=>
        PassesPerson(a,b,homeFeet)||paired&&partner!=null&&!partner.street&&PassesPerson(a,b,partner.p);

    bool CatPath(Vector3 a,Vector3 b){
        if(BlockedByPlayer(a,b))return false;
        var ray=new Ray(a,b-a);
        float length=(b-a).magnitude;
        foreach(var rect in furniture){
            var r=rect;
            // The player's collision margin extends 6 cm over the feeding position.
            if(r.Contains(new Vector2(targets[1].x,targets[1].z)))r.xMax=-1.46f;
            var bounds=new Bounds(new(r.center.x,0,r.center.y),new(r.width,1,r.height));
            if(bounds.IntersectRay(ray,out float hit)&&hit<=length)return false;
        }
        return true;
    }
    void RouteCat(Vector3 p){
        if(CatPath(p,destination)){corner=destination;return;}
        // Dijkstra only on a blocked segment. Reuse the same small buffers on every trip.
        for(int i=0;i<spots.Length;i++){
            float distance=Vector3.Distance(p,spots[i]);
            routes[i]=distance>.0032f&&CatPath(p,spots[i])?distance:float.PositiveInfinity;
            firstStep[i]=spots[i];
        }
        float best=float.PositiveInfinity,nearest=Vector3.Distance(p,destination);
        int fallback=-1;
        corner=p;
        while(true){
            int next=-1;float cost=best;
            for(int i=0;i<spots.Length;i++)
                if(routes[i]>=0&&routes[i]<cost){next=i;cost=routes[i];}
            if(next<0)break;
            routes[next]=-1;
            Vector3 node=spots[next];
            float remaining=Vector3.Distance(node,destination);
            if(remaining<nearest){fallback=next;nearest=remaining;}
            float total=cost+remaining;
            if(total<best&&CatPath(node,destination)){
                best=total;corner=firstStep[next];
            }
            for(int i=0;i<spots.Length;i++){
                float via=cost+Vector3.Distance(node,spots[i]);
                if(via>=routes[i]||via>=best||!CatPath(node,spots[i]))continue;
                routes[i]=via;firstStep[i]=firstStep[next];
            }
        }
        if(float.IsInfinity(best)){
            // If someone stands on the target, wait at the closest reachable spot.
            destination=fallback<0?p:spots[fallback];
            corner=fallback<0?p:firstStep[fallback];
            if(visit>0)visit=0;
            visitTime=0;
        }
    }
    void CatTrip(int task,Vector3 goal){
        if(visit==2&&bend>0)ResetWater(rhythm.water);
        state=task switch{1=>CatState.Eat,2=>CatState.Drink,-1=>CatState.Follow,
            _ when state is CatState.Play or CatState.AskFood=>state,_=>CatState.Explore};
        visit=task;visitTime=0;destination=goal;
        var p=cat.position;p.y=FloorY;
        if(active<0)homeFeet=AnFeet;
        pace=task<0?.62f:task is 1 or 2?.49f:Random.Range(.37f,.54f);
        RouteCat(p);
        if(!Roaming){
            standing=0;
            walker.SetPositionAndRotation(p,cat.rotation);
            cat.gameObject.SetActive(false);
            walker.gameObject.SetActive(true);
        }
    }
    Vector3 caller;
    bool waitingCall;
    void CallCat(Vector3? guest=null){
        if(active>=0)return;
        EndHunt(false);
        if(!AwakeCat){waitingCall=true;caller=guest??AnFeet;wakeClock=rules.wakeSeconds;return;}
        var p=guest??AnFeet;p.y=FloorY;caller=p;
        var goal=Vector3.MoveTowards(p,cat.position,.78f);
        var south=new Vector3(Mathf.Clamp(goal.x,-1.14f,1.18f),FloorY,Mathf.Clamp(goal.z,-2.14f,-.22f));
        var north=new Vector3(Mathf.Clamp(goal.x,-.36f,.51f),FloorY,Mathf.Clamp(goal.z,-.3f,1.91f));
        CatTrip(-1,(south-goal).sqrMagnitude<(north-goal).sqrMagnitude?south:north);
        Play("Mrrp",.34f);
        Say("Mực nghe tiếng gọi.",2);
    }
    void Wander(){
        // Alternate a visit with a quiet spot. Never eat from an empty bowl.
        int task=lastVisit switch{0 or 8 when rhythm.bowl=>1,1 or 0 or 8 when rhythm.water=>2,_=>8};
        if(visit>0||(task==8&&lastVisit==8&&Random.value<.7f))task=0;
        else lastVisit=task;
        Vector3 goal=task switch{
            1 or 2=>new(-1.45f,FloorY,targets[task].z),
            8=>new(-1.1f,FloorY,-.22f),
            _=>spots[Random.Range(0,spots.Length)]};
        if(task==0){
            for(int i=0;i<8&&((goal-cat.position).sqrMagnitude<.9f||BlockedByPlayer(cat.position,goal));i++)
                goal=spots[Random.Range(0,spots.Length)];
        }
        CatTrip(task,goal);
    }
    void TickCatLife(){
        CatUXTick();
        if(!AwakeCat||checking&&!exerciseCat)return;
        if(active<0||observing)homeFeet=AnFeet;
        bool filling=active is 1 or 2;
        if(active>=0&&!(filling&&Roaming)){
            restTime=5;
            return;
        }
        float dt=Mathf.Min(.05f,Time.deltaTime);
        if(!Roaming&&(restTime-=dt)<=0)Decide();
        if(Roaming){
            var p=cat.position;p.y=FloorY;
            if(((p-corner).sqrMagnitude<.00001f&&corner!=destination)||BlockedByPlayer(p,corner))RouteCat(p);
            var to=corner-p;
            var person=(visit<0?caller:homeFeet)-p;
            bool arrived=to.sqrMagnitude<.00001f;
            var aim=arrived?(visit>0?targets[visit]-p:person):to;
            aim.y=0;
            var facing=aim.sqrMagnitude>.0001f?Quaternion.LookRotation(aim):cat.rotation;
            float angle=Quaternion.Angle(cat.rotation,facing);
            float turn=Mathf.Min(angle,Mathf.Clamp(angle*6,65,235)*dt)*(1-bend)*standing;
            float look=Vector3.SignedAngle(cat.forward,aim,Vector3.up);
            headTurn=Mathf.MoveTowards(headTurn,Mathf.Clamp(look,-32,32),dt*145);
            cat.rotation=Quaternion.RotateTowards(cat.rotation,facing,turn);
            float step=0;
            if(!arrived&&angle<42){
                float speed=pace*Mathf.Clamp(to.magnitude*6,.38f,1)*Mathf.Clamp01((42-angle)/28);
                step=Mathf.Min(to.magnitude,dt*speed*(1-bend)*standing);
                cat.position=Vector3.MoveTowards(p,corner,step);
            }
            if(arrived&&angle<6)visitTime+=dt;
            float dip=visitTime>0&&visit>0?Ease(visitTime,0,.55f)*(1-Ease(visitTime,3.3f,4)):0;
            bool lapping=visit==2&&bend>0;
            bend=Mathf.MoveTowards(bend,dip,dt*3);
            if(lapping)WaterLevel(.116f,new Vector3(.036f,0,0),visitTime,bend*.49f);
            float travel=step+.00095f*turn;
            stride+=travel*(2*Mathf.PI/.248f);
            gait=Mathf.MoveTowards(gait,Mathf.Clamp01(travel/Mathf.Max(.001f,dt*.37f)),dt*7);
            bool settle=visitTime>(visit>0?4.15f:.42f)&&gait<.01f;
            standing=Mathf.MoveTowards(standing,settle?0:1,dt*3.5f);
            walker.SetPositionAndRotation(cat.position,cat.rotation);
            WalkPose();
            if(checking)foreach(var r in furniture)
                Debug.Assert(!r.Contains(new Vector2(cat.position.x,cat.position.z))||
                    (r.Contains(new Vector2(targets[1].x,targets[1].z))&&cat.position.x>=-1.451f),"Mực đi vào nội thất");
            if(settle&&standing==0){
                walker.gameObject.SetActive(false);cat.gameObject.SetActive(true);
                if(visit==1&&rhythm.Eat(needs)){
                    ResetFood(false);
                    Say("Mực đã ăn xong. Bát đã trống.");
                    SaveDay();
                }
                bool caught=hunting&&(cat.position-prey).sqrMagnitude<.025f;
                if(state==CatState.Play&&(!hunting||caught))needs.mood=Mathf.Min(100,needs.mood+7);
                if(hunting)EndHunt(caught);
                restTime=visit<0?10:minutes>=CatNeeds.Bedtime&&state==CatState.Explore?12:Random.Range(2.8f,6f);
                state=CatState.Rest;
            }
        }
        ShadowPose();
        targets[0]=Roaming?walkHead.position:cat.position+cat.forward*.105f+Vector3.up*.376f;
    }
    void WalkPose(){
        float t=Time.time;
        float sit=1-Mathf.SmoothStep(0,1,standing);
        walker.localScale=Vector3.Scale(walkScale,new Vector3(1,1+.09f*sit,1-.22f*sit));
        for(int i=0;i<4;i++){
            var paw=paws[i];
            float phase=stride+(i%2)*Mathf.PI+(i>=2?2.38f:0);
            float swing=15*Mathf.Cos(phase)*gait;
            paw.mesh.transform.localRotation=paw.rest*Quaternion.AngleAxis(swing,Vector3.right);
            float lift=Mathf.Max(0,Mathf.Sin(phase));
            paw.mesh.SetBlendShapeWeight(paw.lift,100*gait*lift*lift);
        }
        float breath=.0025f*Mathf.Sin(t*3.1f)*(1-gait)*(1-bend);
        float bobY=CatMotion(.005f*Mathf.Cos(2*stride)*gait+breath);
        float eat=visit==8?0:bend;
        float lap=Mathf.Sin(t*(visit==2?15:9))*eat;
        back.localPosition=backBase+Vector3.up*(bobY-.014f*eat);
        back.localRotation=Quaternion.Euler(10*eat,0,2*Mathf.Sin(stride)*gait)*backRot;
        walkHead.localPosition=neckBase+new Vector3(0,bobY-.065f*eat+.006f*lap+.031f*sit,.081f*eat-.026f*sit);
        walkHead.localRotation=Quaternion.Euler(41*eat-4*lap-32*(bend-eat)+2*gait*Mathf.Cos(2*stride),
            (headTurn+CatMotion(7)*Mathf.Sin(t*1.73f))*(1-bend),2*Mathf.Sin(t))*neckRot;
        walkTail.localRotation=Quaternion.Euler(-11*eat,0,CatMotion(12*Mathf.Sin(t*2)+5*gait*Mathf.Cos(stride-.4f))+57*sit)*brushRot;
        AnimateFace(t,walkFace,walkBlink,walkEar);
    }
}

