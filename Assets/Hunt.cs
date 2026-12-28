using UnityEngine;

public partial class Home
{
    const int Toss=19;
    int catches=>items.catches;
    bool hunting;
    Vector3 prey;

    public static bool AimFloor(Vector3 origin,Vector3 direction,out Vector3 point){
        point=default;
        if(direction.y>-.12f||origin.y<=FloorY)return false;
        var delta=direction*((FloorY-origin.y)/direction.y);
        point=origin+delta;
        delta.y=0;
        return delta.sqrMagnitude>=.5f&&delta.sqrMagnitude<=16 &&
            Mathf.Abs(point.x)<2.1f&&Mathf.Abs(point.z)<2.55f;
    }

    bool TossMouse(Vector3 from,Vector3 direction){
        if(hunting||outside||active>=0||jumping||!AwakeCat||BlockReason(Toss)!=null)return false;
        if(!AimFloor(from,direction,out var point)||(cat.position-point).sqrMagnitude<.38f)return false;
        foreach(var rect in furniture)
            if(rect.Overlaps(new Rect(point.x-.12f,point.z-.12f,.24f,.24f)))return false;
        homeFeet=AnFeet;
        if((AnFeet-point).sqrMagnitude<.22f||paired&&partner!=null&&
            Vector3.ProjectOnPlane(partner.p-point,Vector3.up).sqrMagnitude<.22f)return false;
        // Only start a chase if the route reaches the intended toy, not a fallback.
        var oldDestination=destination;
        var oldCorner=corner;
        int oldVisit=visit;
        float oldTime=visitTime;
        destination=point;RouteCat(cat.position);
        bool reachable=(destination-point).sqrMagnitude<.0001f;
        destination=oldDestination;corner=oldCorner;visit=oldVisit;visitTime=oldTime;
        if(!reachable||!rhythm.TrySpend(Intent.Play))return false;
        chosen=null;Refresh();
        hunting=true;prey=point;
        ShowLure(true,point);
        state=CatState.Play;
        CatTrip(0,point);pace=items.ball?1.28f:1.05f;
        Play("Switch",.23f);
        SaveDay();
        return true;
    }

    void EndHunt(bool caught){
        if(!hunting)return;
        hunting=false;ShowLure(false,prey);
        if(!caught){Say("Đã thu chuột vải.");return;}
        items.catches=(catches+1)%3;
        needs.energy=Mathf.Max(0,needs.energy-6);
        if(catches==0)needs.bond=Mathf.Min(100,needs.bond+3);
        Play("Mrrp",.45f);
        Say(catches==0?"Bắt đủ ba lần!   +3 thân thiết":$"Mực bắt được rồi!   {catches} / 3     ·     G   Ném tiếp");
        if(catches==0)DailyActivity(Toss);
        SaveDay();
    }
}
