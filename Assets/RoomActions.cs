using System.Collections;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public partial class Home
{
    public Transform room;
    readonly Light[] lamps=new Light[3];
    readonly Renderer[] shades=new Renderer[3];
    MaterialPropertyBlock darkShade;
    readonly Transform[] curtains=new Transform[4];
    readonly Vector3[] openScale=new Vector3[4];
    readonly bool[] closed=new bool[2];
    WhiteBalance white;
    ColorAdjustments grade;
    Bloom bloom;

    void InitRoomActions(){
        var profile=roomLight.profile;
        if(!profile.TryGet(out white))white=profile.Add<WhiteBalance>();
        if(!profile.TryGet(out grade))grade=profile.Add<ColorAdjustments>();
        profile.TryGet(out bloom);
        grade.contrast.Override(4);
        grade.saturation.Override(-4);
        bounce=GameObject.Find("Bounce").GetComponent<Light>();
        sill=GameObject.Find("Sill bounce").GetComponent<Light>();
        lamps[0]=lantern;
        lamps[1]=GameObject.Find("Bed").GetComponent<Light>();
        lamps[2]=GameObject.Find("Desk").GetComponent<Light>();
        darkShade=new MaterialPropertyBlock();
        darkShade.SetColor("_EmissiveColor",Color.black);
        for(int j=0;j<3;j++)
            shades[j]=room.Find("Room_"+lamps[j].name+"Glow_FFDE9E").GetComponent<Renderer>();
        for(int j=0;j<4;j++){
            string side=j%2==0?"Left":"Right";
            curtains[j]=room.Find(j<2?"Room_Curtain"+side+"_EAD9BB":"Room_Rings"+side+"_CB924C");
            openScale[j]=curtains[j].localScale;
        }
        Debug.Assert(curtains[0].position.x<0 && curtains[1].position.x>0,"Room curtain pivots reversed");
    }

    float Daylight()=>1-(closed[0]?.42f:0)-(closed[1]?.42f:0);
    Light bounce,sill;
    float lightTime=-1;
    [Range(0f,1f)] public float emotionalWarmth;
    public void SetEmotionalWarmth(float value){ emotionalWarmth=Mathf.Clamp01(value); if(grade!=null) grade.saturation.Override(Mathf.Lerp(-4f,8f,emotionalWarmth)); }
    public static float Dusk(float minute)=>Ease(minute,1080,1170);
    void SetAtmosphere(float minute){
        bool dawn=minute<720;
        float progress=dawn?Ease(minute,405,510):Dusk(minute);
        float day=Daylight();
        white.temperature.Override((dawn?Mathf.Lerp(3,0,progress):Mathf.Lerp(4,-5,progress)) + emotionalWarmth*2f);
        bloom.intensity.Override(outside?.06f:dawn?.055f:Mathf.Lerp(.068f,.108f,progress));
        grade.postExposure.Override(outside?-.12f:dawn?-.04f:Mathf.Lerp(0,.14f,progress));
        sun.color=dawn?Color.Lerp(new(1,.84f,.66f),new(1,.97f,.92f),progress):
            Color.Lerp(new(1,.76f,.51f),new(1,.46f,.25f),progress);
        if(outside){
            sun.intensity=dawn?Mathf.Lerp(49,72,progress):Mathf.Lerp(35,2,progress);
            sky.exposure.Override(dawn?Mathf.Lerp(3.1f,3.65f,progress):Mathf.Lerp(2.85f,-.25f,progress));
            sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.52f,-1,.32f));
            return;
        }
        var dir=dawn?Vector3.Lerp(new(-.51f,-.53f,-1),new(-.27f,-.86f,-1),progress):
            Vector3.Lerp(new(.38f,-.44f,-1),new(.72f,-.18f,-1),progress);
        sun.transform.rotation=Quaternion.LookRotation(dir);
        sun.intensity=(dawn?Mathf.Lerp(56,76,progress):47*(1-progress))*day*day;
        window.intensity=(dawn?Mathf.Lerp(76,87,progress):Mathf.Lerp(51,10,progress))*day;
        window.color=dawn?new(.84f,.92f,1):Color.Lerp(new(.65f,.78f,1),new(.35f,.49f,1),progress);
        lantern.intensity=dawn?11:Mathf.Lerp(28,39,progress);
        bounce.intensity=dawn?15:Mathf.Lerp(17,10,progress);
        bounce.color=dawn?new(1,.95f,.88f):Color.Lerp(new(1,.88f,.78f),new(1,.76f,.55f),progress);
        sill.intensity=(dawn?5:Mathf.Lerp(5,.8f,progress))*day;
        city.SetTexture("_UnlitColorMap",skies[dawn?0:minute>=1155?2:1]);
        city.SetColor("_UnlitColor",dawn?new(1.72f,1.74f,1.8f):
            Color.Lerp(new(1.78f,1.66f,1.57f),new(1.28f,1.42f,1.99f),progress));
        for(int j=0;j<3;j++)shades[j].SetPropertyBlock(lamps[j].enabled?null:darkShade);
    }

    string RoomVerb(int i){
        if(i>=15)return (closed[i-15]?"Mở rèm":"Kéo rèm")+(i==15?" trái":" phải");
        return (lamps[i-12].enabled?"Tắt ":"Bật ")+(i==12?"đèn trần":i==13?"đèn đầu giường":"đèn bàn");
    }

    IEnumerator UseRoom(int i){
        var eye=ActionEye;var transform=eye.transform;
        active=i;focus=-1;noticeUntil=0;
        int side=i-15;
        bool curtain=side>=0,opening=curtain&&closed[side],changed=false;
        Vector3 from=transform.position;
        Quaternion rot=transform.rotation;
        float fov=eye.fieldOfView,duration=curtain?2.85f:2.15f;
        Vector3 offset=i switch{
            12=>new(.025f,.008f,.016f),
            13=>new(.143f,.02f,-.027f),
            14=>new(-.085f,.023f,-.01f),
            _=>new(i==15?.065f:-.065f,.055f,.005f)
        };
        Vector3 view=i switch{
            12=>new(.13f,.245f,.56f),
            13=>new(.61f,.26f,-.215f),
            14=>new(-.53f,.25f,-.17f),
            _=>new(i==15?.16f:-.16f,.19f,-.607f)
        };
        float startSun=sun.intensity,startWindow=window.intensity;
        float lightBefore=Daylight();
        for(float t=0;;t+=Time.deltaTime){
            float u=handPhase=Mathf.Min(t/duration,1);
            float lean=Ease(u,0,.27f)*(1-Ease(u,.75f,1));
            float reach=Ease(u,.16f,.36f)*(1-Ease(u,.67f,.84f));
            if(curtain){
                float pull=Ease(u,.36f,.67f);
                float amount=opening?1-pull:pull;
                for(int j=side;j<4;j+=2){
                    var scale=openScale[j];
                    scale.x*=1+2.18f*amount;
                    curtains[j].localScale=scale;
                }
                targets[i].x=(i==15?-1:1)*Mathf.Lerp(1.48f,.18f,amount);
                float ratio=1+(opening?.42f:-.42f)*pull/lightBefore;
                window.intensity=startWindow*ratio;
                sun.intensity=startSun*ratio*ratio;
            }else if(!changed && u>=.47f){
                var lamp=lamps[i-12];
                lamp.enabled=!lamp.enabled;
                Play("Switch",.35f);Refresh();changed=true;
            }
            Vector3 at=targets[i],close=at+view;
            Quaternion look=Quaternion.LookRotation(-view);
            transform.SetPositionAndRotation(Vector3.Lerp(from,close,lean),Quaternion.Slerp(rot,look,lean));
            eye.fieldOfView=Mathf.Lerp(fov,curtain?60:50,lean);
            hand.gameObject.SetActive(!observing&&reach>0);
            Quaternion wrist=Quaternion.LookRotation(Vector3.ProjectOnPlane(-view,Vector3.up))*Quaternion.Euler(-15,-16,8);
            float tap=curtain?0:.04f*(1-Ease(u,.37f,.47f)*(1-Ease(u,.5f,.61f)));
            Vector3 tip=at+offset+look*new Vector3(.19f,-.31f,-.25f)*(1-reach)-wrist*Vector3.forward*tap;
            hand.SetPositionAndRotation(tip-wrist*(curtain?new Vector3(-.009f,-.032f,.173f):new Vector3(-.04f,-.029f,.164f)),wrist*restHand);
            if(u>=1)break;
            yield return null;
        }
        if(curtain){closed[side]=!opening;Refresh();}
        active=-1;
    }
}


