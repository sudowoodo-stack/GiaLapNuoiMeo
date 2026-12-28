using System.Collections;
using UnityEngine;

public partial class Home
{
    public GameObject street;
    public Transform bag,orange;
    public Transform slice;
    public Transform[] koi;
    bool outside;
    Inventory items=new Inventory();
    Transform cushion;
    int Budget=>rules.dailyBudget-items.spent;
    bool AtShop(Vector3 point){
        var p=point-streetOrigin;
        return p.x>=-7.3f&&p.x<=-.65f&&p.z>=2.1f&&p.z<=3.26f;
    }
    string InventoryText=>$"Cá hồi × {items.salmon}    ·    Cam × {(HasOrange?1:0)}    ·    {(items.ball?"Bóng chuông":"Bóng thường")}    ·    {(items.mat?"Có đệm":"Chưa có đệm")}";
    void ShowItems(){
        pantry.gameObject.SetActive(items.salmon>0);
        if(items.mat&&!cushion){
            cushion=CareProp("Muc cushion",PrimitiveType.Cylinder,new(.56f,.009f,.44f),new(.21f,.48f,.46f));
            cushion.position=spots[2]+Vector3.down*.006f;
        }
        if(cushion)cushion.gameObject.SetActive(items.mat);
    }
    bool HasOrange=>Has(12)&&!Has(15);
    float gathering;
    Transform pantry;
    static readonly Vector3 streetOrigin=new(160,0,0);
    readonly Vector3[] stops={new(0,1,-4.15f),new(-5.8f,1.08f,3.9f),new(-2.1f,1.08f,3.9f),
        new(6.95f,.345f,1),new(3.65f,.46f,3.84f)};

    void InitStreet(){
        street.SetActive(false);
        orange.localScale*=.69f;
        orange.position+=Vector3.down*.018f;
        pantry=Instantiate(bag,new Vector3(-2.18f,.166f,-1.22f),Quaternion.Euler(0,-95,0)*bag.rotation);
        Debug.Assert(StreetClear(streetOrigin+new Vector3(5.7f,1.54f,1))&&!StreetClear(streetOrigin+stops[3]));
    }
    void RefreshStreet(){
        bag.gameObject.SetActive(!Has(11));
        ShowItems();
        orange.gameObject.SetActive(!Has(12));
    }
    void UpdateStreet(){
        if(active!=24)gathering=Mathf.MoveTowards(gathering,0,Time.deltaTime*.27f);
    }
    bool StreetClear(Vector3 worldPos){
        var p=worldPos-streetOrigin;
        return p.x>=-8&&p.x<=5.95f&&p.z>=-3.64f&&p.z<=3.25f;
    }
    bool StreetAvailable(int id)=>id switch{
        20=>!outside,21=>outside,25=>outside&&(!Has(14)||HasOrange),
        22=>outside&&!Has(11)&&items.CanBuy(rules,id),
        23=>outside&&!Has(12)&&items.CanBuy(rules,id),
        26 or 27=>outside&&items.CanBuy(rules,id),24=>outside&&!Has(13),_=>false};
    int StreetFocus(){
        int hit=-1;
        float best=.79f;
        for(int id=21;id<=25;id++){
            if(!StreetAvailable(id)&&!(id==22&&!Has(11)||id==23&&!Has(12)))continue;
            var d=streetOrigin+stops[id-21]-transform.position;
            float range=id==24?2.4f:1.85f;
            if(d.x*d.x+d.z*d.z>range*range)continue;
            float score=Vector3.Dot(transform.forward,d.normalized);
            if(score>best){hit=id;best=score;}
        }
        return hit;
    }
    string StreetVerb(int id)=>id switch{
        20=>"Xuống tầng 1",21=>"Lên tầng 5",
        22 when items.salmon>9=>"Túi hạt đã đầy",
        22 or 23 when Budget<rules.Price(id)=>"Còn thiếu "+HomeRules.Money(rules.Price(id)-Budget),
        22=>"Mua hạt · "+HomeRules.Money(rules.kibblePrice),23=>"Mua cam · "+HomeRules.Money(rules.orangePrice),
        26=>"Mua bóng chuông",27=>"Mua đệm cho Mực",24=>"Cho cá koi ăn",25=>HasOrange?"Ngồi ăn cam":"Ngồi nghỉ",_=>""};

    IEnumerator Outing(int id){
        var eye=ActionEye;var transform=eye.transform;
        if(!StreetAvailable(id))yield break;
        active=id;focus=-1;noticeUntil=0;
        if(id is 26 or 27){
            if(items.Buy(rules,id)){
                Play("Switch",.42f);ShowItems();
                Say(id==26?"Đã mua bóng chuông. Dùng T để chơi.":"Đã đặt đệm cạnh giường.");
            }
            yield return null;
            active=-1;yield break;
        }
        if(id<=21){
            Play("Door");
            for(float t=0;t<1;t+=Time.deltaTime/.42f){fade=Ease(t,0,1);yield return null;}
            yield return Ride(id==20);
            outside=id==20;
            street.SetActive(outside);
            yaw=outside?-12:0;pitch=outside?2:24;
            var entry=new Vector3(0,1.54f,-2.15f);
            if(!outside&&!Clear(entry))entry.x=.63f;
            transform.SetPositionAndRotation(outside?streetOrigin+new Vector3(0,1.54f,-2.97f):entry,Quaternion.Euler(pitch,yaw,0));
            Refresh();
            Play("Street",outside?.46f:.12f);
            for(float t=0;t<1;t+=Time.deltaTime/.55f){fade=1-Ease(t,0,1);yield return null;}
            fade=0;active=-1;
            Say(outside?"Tầng 1 · Quầy hàng bên trái, hồ koi bên phải.":"Tầng 5 · Đã về nhà.");
            yield break;
        }

        bool sit=id==25,eat=sit&&HasOrange,feed=id==24;
        var item=eat?slice:id==22?bag:orange;
        var original=item.position;
        var baseRot=item.rotation;
        var from=transform.position;
        var rot=transform.rotation;
        var target=streetOrigin+stops[id-21];
        var close=sit?target+Vector3.up*.71f:feed?streetOrigin+new Vector3(5.7f,1.54f,1):target+new Vector3(0,.405f,-.69f);
        var pose=sit?Quaternion.Euler(10,180,0):Quaternion.LookRotation(target-close);
        var palm=feed?hand:jug;
        float duration=sit?6.4f:feed?4.9f:3.65f;
        bool sounded=false;
        for(float elapsed=0;elapsed<duration;elapsed+=Time.deltaTime){
            float t=handPhase=elapsed/duration;
            float view=Ease(t,0,.21f)*(1-Ease(t,.81f,1));
            float reach=Ease(t,.14f,.29f)*(1-Ease(t,.71f,.84f));
            transform.SetPositionAndRotation(Vector3.Lerp(from,close,view)+Vector3.up*(.006f*view*Mathf.Sin(2*elapsed)),Quaternion.Slerp(rot,pose,view));
            eye.fieldOfView=Mathf.Lerp(64,sit?62:feed?51:54,view);
            if(!sounded&&t>.29f){Play(sit?"Sheets":id==23?"Switch":"Bag",.27f);sounded=true;}
            if(sit&&!eat){yield return null;continue;}
            palm.gameObject.SetActive(!observing&&reach>0);
            var offset=pose*new Vector3(.32f,-.42f,-.22f)*(1-reach);
            if(feed){
                gathering=Ease(t,.23f,.66f);
                var point=close+new Vector3(.63f, -.37f+.049f*Mathf.Sin(35*t),-.12f+.07f*Mathf.Sin(21*t));
                var wrist=Quaternion.Euler(23+9*Mathf.Sin(35*t),57,12);
                hand.SetPositionAndRotation(point+offset-wrist*new Vector3(0,-.032f,.17f),wrist*restHand);
                for(int k=0;k<grains.Length;k++){
                    float release=.29f+.029f*k;
                    float u=(t-release)/.105f;
                    var g=grains[k];
                    g.gameObject.SetActive(u>=0&&u<1);
                    if(u<0||u>=1)continue;
                    var start=close+new Vector3(.63f,-.37f+.049f*Mathf.Sin(35*release),-.12f+.07f*Mathf.Sin(21*release));
                    g.position=Vector3.Lerp(start,target+new Vector3(.21f*Mathf.Sin(8*k),0,.26f*Mathf.Cos(4*k)),u)+Vector3.up*(1.32f*u*(1-u));
                    g.localScale=Vector3.one*.013f;
                }
            }else if(eat){
                float bite=Ease(t,.39f,.54f);
                var center=close+pose*Vector3.Lerp(new Vector3(.027f,-.05f,.305f),new Vector3(.008f,-.093f,.077f),bite)+offset;
                var turn=pose*Quaternion.Euler(8+12*bite,-14+6*Mathf.Sin(16*t),-12+4*Mathf.Sin(22*t));
                slice.gameObject.SetActive(reach>0&&t<.54f);
                slice.SetPositionAndRotation(center,turn*baseRot);
                var wrist=turn*Quaternion.Euler(12,-36,-82);
                jug.SetPositionAndRotation(center+turn*new Vector3(.021f,.009f,0)-wrist*new Vector3(-.05f,-.025f,.076f),wrist*restHand);
            }else{
                float lift=Ease(t,.29f,.49f);
                var held=close+pose*new Vector3(.045f,-.025f,.49f);
                var center=Vector3.Lerp(original,held,lift)+Vector3.up*(.069f*Mathf.Sin(lift*Mathf.PI))+offset*lift;
                var turn=Quaternion.Euler(13*lift,-11*lift,5*Mathf.Sin(10*t)*lift);
                item.SetPositionAndRotation(center,turn*baseRot);
                var wrist=turn*Quaternion.Euler(12,-36,-82);
                var contact=turn*Vector3.right*(id==22?.109f:.034f);
                jug.SetPositionAndRotation(center+contact+offset*(1-lift)-wrist*new Vector3(-.05f,-.025f,.076f),wrist*restHand);
            }
            yield return null;
        }
        palm.gameObject.SetActive(false);
        item.SetPositionAndRotation(original,baseRot);
        if(eat)slice.gameObject.SetActive(false);
        if(feed)foreach(var g in grains){g.gameObject.SetActive(false);g.localScale=new(.016f,.011f,.014f);}
        transform.SetPositionAndRotation(from,rot);eye.fieldOfView=64;
        outingMinutes+=sit?12:5;
        if(id is 22 or 23)items.Buy(rules,id);
        done|=1<<(id-11);
        if(eat)done|=1<<15;
        Refresh();active=-1;
        Say(id switch{22=>"Đã mua hạt cá hồi cho Mực.",23=>"Đã mua cam. Ra ghế gỗ ngồi ăn nhé.",24=>"Đàn cá koi đã ăn xong.",
            _=>eat?"Cam ngọt mát.":"Ngồi nghỉ một chút thật dễ chịu."});
    }
}
