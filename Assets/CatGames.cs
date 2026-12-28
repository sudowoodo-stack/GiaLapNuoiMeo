using System.Collections;
using UnityEngine;

public partial class Home
{
    Transform careBall,careTowel;
    bool careCue,carePressed,careHit;
    int tapSent;
    public static float CareCenter(int id)=>id switch{0=>.43f,1=>.52f,2=>.58f,3=>.65f,_=>.48f};
    public static bool InWindow(float phase,int id)=>Mathf.Abs(phase-CareCenter(id))<=.077f;

    void CareBeat(int id,float phase){
        careCue=true;
        if(Guest)CatUXTick();
        if(carePressed||observing||checking||phase<.06f)return;
        if(Input.GetKeyDown(careKeys[careIndex])||Input.GetKeyDown(KeyCode.JoystickButton0)||Input.GetMouseButtonDown(0))PressCare();
    }
    void PressCare(){
        if(!careCue||carePressed||active is not (0 or 1 or 2 or 3 or 17))return;
        carePressed=true;
        careHit=InWindow(handPhase,active);
        if(Guest){tapSent=active+1;sendAt=0;}
        if(careHit)Play("Purr",.23f);
    }
    void DrawCareBeat(float w){
        float x=w/2-220,y=777;
        Panel(x,y,440,84,Ink,15);
        string label=carePressed?(careHit?"Đúng nhịp · Mực thích lắm!":"Lệch nhịp · Vẫn hoàn thành"):
            InWindow(handPhase,active)?$"Nhấn ngay · {careKeys[careIndex]} / chuột / nút 0":$"{careKeys[careIndex]} · F9 đổi phím · F7/F8 hỗ trợ";
        Label(x+10,y+5,420,39,label,CatCueTextSize,carePressed?Honey:Ivory,TextAnchor.MiddleCenter);
        Panel(x+20,y+52,400,8,new(.25f,.34f,.35f),4);
        Panel(x+20+400*(CareCenter(active)-.077f),y+48,61.6f,16,CatCueColor,5);
        Panel(x+17+400*handPhase,y+43,6,26,Color.white,3);
    }

    Transform CareProp(string label,PrimitiveType shape,Vector3 size,Color color){
        var obj=GameObject.CreatePrimitive(shape);
        obj.name=label;
        var collider=obj.GetComponent<Collider>();
        collider.enabled=false;
        Destroy(collider);
        var renderer=obj.GetComponent<Renderer>();
        renderer.sharedMaterial=fishPellet;
        var tint=new MaterialPropertyBlock();
        tint.SetColor("_BaseColor",color);
        tint.SetFloat("_Smoothness",.23f);
        renderer.SetPropertyBlock(tint);
        obj.transform.localScale=size;
        obj.SetActive(false);
        return obj.transform;
    }

    IEnumerator CatGame(int id){
        bool wash=id==17;
        if(wash&&!careTowel){
            careTowel=CareProp("Folded towel",PrimitiveType.Cube,new(.128f,.023f,.089f),new(.38f,.79f,.75f));
            foreach(float x in new[]{-.38f,.38f}){
                var seam=CareProp("Hem",PrimitiveType.Cube,new(.055f,1.03f,1.025f),Color.white);
                seam.SetParent(careTowel,false);
                seam.localPosition=Vector3.right*x;
                seam.gameObject.SetActive(true);
            }
        }
        if(!wash&&!careBall)careBall=CareProp("Muc ball",PrimitiveType.Sphere,Vector3.one*.076f,new(1,.32f,.075f));
        if(!wash&&items.ball){
            var blue=new MaterialPropertyBlock();
            blue.SetColor("_BaseColor",new Color(.08f,.62f,.93f));
            careBall.GetComponent<Renderer>().SetPropertyBlock(blue);
            Play("Bowl",.14f);
        }
        var prop=wash?careTowel:careBall;
        var cam=ActionEye;
        Debug.Assert((id is 17 or 18)&&active==id&&prop&&cam&&fishPellet.shader.name=="HDRP/Lit");
        var view=cam.transform;
        var start=view.position;
        var rot=view.rotation;
        float fov=cam.fieldOfView,phase=handPhase,oldPet=pet,paw=seatedBody.GetBlendShapeWeight(pawKey);
        var pos=hand.position;
        var pose=hand.rotation;
        bool visible=hand.gameObject.activeSelf;
        var front=cat.rotation*Quaternion.Euler(0,180,0);
        var close=cat.position+front*new Vector3(.085f,wash?.61f:.39f,-.86f);
        var look=Quaternion.LookRotation(cat.position+Vector3.up*(wash?.34f:.21f)-close);
        int soundsPlayed=0;
        try{
            for(float t=0;t<1;t+=Time.deltaTime/(wash?4.8f:3.9f)){
                handPhase=t;
                if(wash)CareBeat(id,t);
                float zoom=Ease(t,0,.21f)*(1-Ease(t,.8f,1));
                float reach=Ease(t,.16f,.31f)*(1-Ease(t,.72f,.84f));
                view.SetPositionAndRotation(Vector3.Lerp(start,close,zoom),Quaternion.Slerp(rot,look,zoom));
                cam.fieldOfView=Mathf.Lerp(fov,wash?43:49,CatMotion(zoom));
                prop.gameObject.SetActive(reach>.001f);
                var approach=front*new Vector3(.3f,-.085f,-.21f)*(1-reach);
                Vector3 tip;
                if(wash){
                    float wave=Mathf.Sin((t-.31f)*Mathf.PI*14)*reach;
                    pet=reach*(.72f+.21f*wave);
                    var p=head.TransformPoint(new Vector3(.014f,-.033f+.029f*wave,.111f))+approach;
                    prop.SetPositionAndRotation(p,front*Quaternion.Euler(8+wave*6,-14,2));
                    tip=p+Vector3.up*.014f;
                    if(soundsPlayed<3&&t>.31f+soundsPlayed*.14f){
                        Play("Stroke",.25f);soundsPlayed++;
                    }
                }else{
                    float flight=Mathf.Clamp01((t-.31f)/.41f);
                    float arc=Ease(flight,0,.49f)*(1-Ease(flight,.51f,1));
                    var hold=cat.position+front*new Vector3(.19f,.108f,-.56f)+approach;
                    var pad=cat.position+front*new Vector3(.095f,.145f,-.276f);
                    prop.SetPositionAndRotation(Vector3.Lerp(hold,pad,arc)+Vector3.up*(.26f*arc*(1-arc)),
                        front*Quaternion.Euler(360*arc,0,0));
                    tip=hold+front*new Vector3(.022f+.15f*arc,.012f,-.031f);
                    float raise=Ease(t,.39f,.51f)*(1-Ease(t,.54f,.68f));
                    seatedBody.SetBlendShapeWeight(pawKey,100*raise);
                    if(soundsPlayed==0&&t>=.515f){Play("Mrrp",.44f);soundsPlayed++;}
                }
                hand.gameObject.SetActive(!observing&&reach>.001f);
                var wrist=front*Quaternion.Euler(wash?16:9,-32,3);
                hand.SetPositionAndRotation(tip-wrist*new Vector3(0,-.032f,.17f),wrist*restHand);
                yield return null;
            }
        }finally{
            view.SetPositionAndRotation(start,rot);cam.fieldOfView=fov;
            prop.gameObject.SetActive(false);
            hand.SetPositionAndRotation(pos,pose);hand.gameObject.SetActive(visible);
            seatedBody.SetBlendShapeWeight(pawKey,paw);
            pet=oldPet;handPhase=phase;active=-1;
        }
    }
}
