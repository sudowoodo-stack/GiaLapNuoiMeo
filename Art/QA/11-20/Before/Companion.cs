using UnityEngine;

public partial class Home
{
    public Transform anAvatar,linhAvatar;
    Transform companion,companionShadow;
    readonly (Transform part,Vector3 position,Quaternion rotation)[] joints=new (Transform,Vector3,Quaternion)[12];
    float companionYaw,companionPitch,companionStep,companionWalk,companionBend,companionReach;
    Quaternion avatarAxes;
    SkinnedMeshRenderer friendFace;
    int friendBlink;

    void HideCompanion(){
        if(!companion)return;
        companion.gameObject.SetActive(false);
        companionShadow.gameObject.SetActive(false);
        foreach(var j in joints){
            j.part.localPosition=j.position;
            j.part.localRotation=j.rotation;
        }
        companion=null;
    }

    void ShowCompanion(bool isFemale,Vector3 feet,float yaw,float pitch,bool crouching,int action){
        var avatar=isFemale?linhAvatar:anAvatar;
        if(!avatar){HideCompanion();return;}
        bool snap=avatar!=companion||(avatar.position-feet).sqrMagnitude>4;
        if(avatar!=companion){
            HideCompanion();
            companion=avatar;
            // Blender keeps the second export's .001 suffix.
            string suffix=avatar.Find("Body")?"":".001";
            void Bind(int i,Transform parent,string key){
                var part=parent.Find(key+suffix);
                joints[i]=(part,part.localPosition,part.localRotation);
            }
            Bind(0,avatar,"Body");Bind(1,avatar,"Head");
            friendFace=joints[1].part.GetComponent<SkinnedMeshRenderer>();
            friendBlink=Shape(friendFace,"Blink");
            for(int i=0;i<2;i++){
                string side=i==0?"L":"R";
                Bind(2+i,avatar,"Arm"+side);Bind(4+i,joints[2+i].part,"Forearm"+side);
                Bind(6+i,avatar,"Leg"+side);Bind(8+i,joints[6+i].part,"Shin"+side);
                Bind(10+i,avatar,"Shoe"+side);
            }
            avatarAxes=Quaternion.Euler(0,joints[2].position.x>joints[3].position.x?180:0,0);
            Debug.Assert(joints[1].position.y>joints[2].position.y&&joints[6].position.y>0,"Sai trục nhân vật co-op");
            avatar.gameObject.SetActive(true);
            if(!companionShadow){
                companionShadow=Instantiate(contactShadow);
                companionShadow.localScale=new Vector3(.67f,.48f,1);
            }
            companionShadow.gameObject.SetActive(true);
        }
        float dt=Time.unscaledDeltaTime,t=Time.unscaledTime;
        float blinkPhase=Mathf.Repeat(t+(isFemale?1.5f:0),4.6f);
        friendFace.SetBlendShapeWeight(friendBlink,100*Ease(blinkPhase,0,.06f)*(1-Ease(blinkPhase,.06f,.19f)));
        float mix=snap?1:1-Mathf.Exp(-15*dt);
        var delta=(feet-avatar.position)*mix;
        companionYaw=Mathf.LerpAngle(companionYaw,yaw,mix);
        companionPitch=Mathf.Lerp(companionPitch,Mathf.Clamp(pitch,-38,48),mix);
        var facing=Quaternion.Euler(0,companionYaw,0);
        avatar.SetPositionAndRotation(avatar.position+delta,facing*avatarAxes);
        float distance=snap?0:delta.magnitude;
        companionWalk=Mathf.Lerp(companionWalk,Mathf.Clamp01(distance/Mathf.Max(.001f,dt*1.35f)),mix);
        bool low=action is 0 or 1 or 2 or 3 or 10 or 11 or 17 or 18 or 25;
        bool working=action is 4 or 25;
        bool reaching=action>=0&&action is not (5 or 6 or 20 or 21 or 25);
        companionBend=Mathf.Lerp(companionBend,crouching||low?1:working?.48f:0,mix);
        companionReach=Mathf.Lerp(companionReach,reaching?1:0,mix);
        companionStep=Mathf.Repeat(companionStep+distance*(4.7f+2*companionBend),2*Mathf.PI);
        float phase=Mathf.Sin(companionStep)*companionWalk;
        var direction=Quaternion.Inverse(facing)*delta.normalized;
        float strideAngle=phase*(22-11*companionBend);
        float breath=Mathf.Sin(2.35f*t);
        float lean=(27+14*companionReach)*companionBend+5*companionReach+2*companionWalk+.55f*breath;
        float squat=56*companionBend;
        float scale=joints[6].position.y/.9f;
        var hip=(joints[6].position+joints[7].position)*.5f;
        float floor=float.PositiveInfinity;
        float cycle=Mathf.Sin(t*(action==4?12:5));
        for(int i=0;i<2;i++){
            float side=i==0?-1:1;
            var leg=joints[6+i];
            float lift=12*companionWalk*Mathf.Max(0,side*Mathf.Cos(companionStep));
            var thigh=Quaternion.Euler(-squat-side*strideAngle*direction.z-lift,0,side*(6*companionBend+strideAngle*direction.x));
            leg.part.localRotation=avatarAxes*thigh*avatarAxes*leg.rotation;
            var shin=joints[8+i];
            var knee=Quaternion.Euler(2*squat+2*lift,0,0);
            var legAxes=avatarAxes*leg.rotation;
            shin.part.localRotation=Quaternion.Inverse(legAxes)*knee*legAxes*shin.rotation;
            // Shoes pivot at the sole, 9 cm below the ankle in the 1.74 m rig.
            var ankle=thigh*(new Vector3(0,-.41f,.01f)+knee*new Vector3(0,-.4f,-.01f));
            var sole=leg.position+avatarAxes*(ankle-Vector3.up*.09f)*scale;
            joints[10+i].part.localPosition=sole;
            floor=Mathf.Min(floor,sole.y);
            float use=(i==1||working?1:.18f)*companionReach;
            float raise=action switch{4=>32,7 or 9=>49,12 or 13 or 14 or 15 or 16=>68,_=>39};
            float curl=action switch{4=>51,7 or 9=>92,2 or 10=>34,_=>17};
            var arm=joints[2+i];
            var armAxes=avatarAxes*arm.rotation;
            arm.part.localRotation=avatarAxes*Quaternion.Euler(side*phase*16-3-use*(raise+5*side*cycle),-side*12*use,side*4*companionBend)*armAxes;
            var elbow=joints[4+i];
            elbow.part.localRotation=Quaternion.Inverse(armAxes)*Quaternion.Euler(-5-use*(curl+4*cycle),0,0)*armAxes*elbow.rotation;
        }
        var offset=avatarAxes*new Vector3(.018f*phase*scale,-floor,-.087f*companionBend*scale);
        var trunk=avatarAxes*Quaternion.Euler(lean,-4*phase,0)*avatarAxes;
        for(int i=0;i<4;i++){
            var j=joints[i];
            j.part.localPosition=hip+offset+trunk*(j.position-hip);
        }
        for(int i=6;i<8;i++){
            joints[i].part.localPosition=joints[i].position+offset;
            joints[i+4].part.localPosition+=offset;
        }
        var center=(joints[10].part.position+joints[11].part.position)*.5f;
        companionShadow.SetPositionAndRotation(new(center.x,.015f,center.z),facing*Quaternion.Euler(90,0,0));
        if(checking)Debug.Assert(Mathf.Abs(Mathf.Min(joints[10].part.position.y,joints[11].part.position.y))<.002f,"Chân lệch sàn");
        joints[0].part.localRotation=trunk*joints[0].rotation;
        joints[1].part.localRotation=avatarAxes*Quaternion.Euler(companionPitch+.65f*breath,4*phase,0)*avatarAxes*joints[1].rotation;
        if(action is 1 or 2 or 3 or 10&&tools.gameObject.activeSelf){
            var forearm=joints[5].part;
            var palm=Quaternion.Inverse(avatarAxes*joints[3].rotation*joints[5].rotation)*new Vector3(.01f,-.35f,.05f);
            var target=Quaternion.FromToRotation(forearm.rotation*palm,tools.position-forearm.position);
            forearm.rotation=Quaternion.RotateTowards(Quaternion.identity,target,40)*forearm.rotation;
        }
    }
}
