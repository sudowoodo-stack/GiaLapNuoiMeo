using UnityEngine;
using UnityEngine.Rendering.HighDefinition;
using System.Collections;
using System.Linq;
using System.IO;

public partial class Home : MonoBehaviour
{
    public Transform cat,hand,care;
    public Transform grip,jug,typing,left;
    public Light sun;
    public UnityEngine.Rendering.Volume roomLight;
    public Renderer horizon;
    public Texture2D[] skies;
    public Texture2D journal;
    public Renderer rug;
    public Texture2D linen;
    bool reading;
    public Transform tools,nap,cup,drink,chopsticks,rice;
    public GameObject dinner,food,restSticks;
    public Transform hourHand,minuteHand;
    public Quaternion hourRest,minuteRest;
    public Renderer agenda;
    public Texture2D workday;
    Texture eveningAgenda;
    Vector3 sleepingScale;
    float feeding;
    public Transform[] fans,fish;
    float handPhase;
    float walked;
    AudioSource footstep;
    public GameObject report;
    public GameObject stream;
    public Transform[] grains;
    public AudioClip[] sounds;
    Transform head,tail;
    Quaternion restHead,restTail,restHand;
    Camera eye;
    HDAdditionalCameraData hd;
    AudioSource fx;
    Light window,lantern;
    Transform eyeLight,rimLight;
    SkinnedMeshRenderer face,rightKeys,leftKeys;
    int blink,ear;
    float pet;
    DepthOfField focusLens;
    Material city;
    static int Shape(SkinnedMeshRenderer r,string name){
        var m=r.sharedMesh;
        for(int i=0;i<m.blendShapeCount;i++)if(m.GetBlendShapeName(i).EndsWith(name))return i;
        throw new System.InvalidOperationException(name+" missing on "+r.name);
    }
    readonly string[] verbs={"Vuốt ve Mực","Cho Mực ăn","Thay nước","Dọn khay cát","Thử bản game","Đi ngủ","Đến văn phòng","Uống cà phê","Cho cá ăn","Ăn tối","Tưới cây bên cửa sổ"};
    readonly string[] cues={"Purr","Kibble","Water","Litter","Keys","Door","Door"};
    readonly Vector3[] targets={new(0,.39f,-.105f),new(-1.8f,.13f,-.71f),new(-1.8f,.13f,-1.01f),new(-2,.2f,-1.93f),new(1.85f,.8f,1.59f),new(-1.36f,.55f,1.48f),new(-.27f,.99f,-2.88f),new(1.968f,.969f,-.48f),new(-2.15f,1.1f,-.02f),new(2.04f,.97f,-1.985f),new(-.46f,.31f,2.5f),Vector3.zero,
        new(.669f,1.246f,-2.955f),new(-2.27f,1.26f,2.04f),new(1.77f,1.18f,2.387f),new(-1.48f,1.45f,2.8f),new(1.48f,1.45f,2.8f)};
    readonly Rect[] furniture={
        new(-2.5f,.13f,1.79f,2.77f),new(-.83f,2.14f,.63f,.9f),new(1.43f,.48f,1.1f,2.25f),new(.9f,1.08f,.75f,.93f),
        new(1.85f,-.37f,.7f,1),new(1.63f,-2.98f,1,.94f+2),new(-2.5f,-3,2,.64f),
        new(-2.5f,-.53f,.68f,1.02f),new(-2.5f,-1.33f,1.11f,.94f),new(-2.49f,-2.42f,1,.97f)};
    int day=1,done,focus=-1,active=-1;
    float pitch=23,yaw,bob,noticeUntil,fade,minutes=1080;
    bool morning,paused,hide,checking;
    string note="";
    const string SaveKey="muc.day.v2";
    SkinnedMeshRenderer seatedBody,seatedTail;
    int pawKey,curlKey,outingMinutes;
    VisualEnvironment environment;
    HDRISky sky;
    bool Has(int i)=>(done & (1<<i))!=0;
    bool Available(int i)=>i switch{
        0=>!Roaming,
        11=>false,>=12=>true,
        4=>morning||!Has(4),
        5=>!morning&&(done&15)==15,
        6=>true,
        7=>morning&&!Has(7),
        8=>!Has(8),
        9=>!morning&&!Has(9),
        10=>morning&&!Has(10),
        _=>!morning&&!Has(i)};
    string Verb(int i)=>i>=20?StreetVerb(i):i>=12?RoomVerb(i):i==6&&!morning?StreetVerb(20):i==0&&!AwakeCat?"Ngắm Mực ngủ":i==4&&morning?"Làm việc tại nhà":verbs[i];
    void Start(){
        eye=GetComponent<Camera>();hd=GetComponent<HDAdditionalCameraData>();
        window=GameObject.Find("Window").GetComponent<Light>();
        lantern=GameObject.Find("Paper").GetComponent<Light>();
        eyeLight=GameObject.Find("Catch").transform;rimLight=GameObject.Find("Rim").transform;
        head=cat.GetComponentsInChildren<Transform>().First(t=>t.name=="Head");
        tail=cat.GetComponentsInChildren<Transform>().First(t=>t.name=="Tail");
        face=head.GetComponent<SkinnedMeshRenderer>();blink=Shape(face,"Blink");ear=Shape(face,"EarFlick");
        rightKeys=typing.GetComponentInChildren<SkinnedMeshRenderer>(true);
        leftKeys=left.GetComponentInChildren<SkinnedMeshRenderer>(true);
        city=horizon.material;
        eveningAgenda=agenda.sharedMaterial.GetTexture("_UnlitColorMap");
        roomLight.profile.TryGet(out focusLens);
        roomLight.profile.TryGet(out environment);roomLight.profile.TryGet(out sky);
        seatedBody=cat.Find("Body").GetComponent<SkinnedMeshRenderer>();
        seatedTail=tail.GetComponent<SkinnedMeshRenderer>();
        pawKey=Shape(seatedBody,"Paw");curlKey=Shape(seatedTail,"TailCurl");
        restHead=head.localRotation;restTail=tail.localRotation;restHand=hand.rotation;

        sleepingScale=nap.localScale;
        footstep=gameObject.AddComponent<AudioSource>();
        fx=gameObject.AddComponent<AudioSource>();
        var ambient=gameObject.AddComponent<AudioSource>();ambient.clip=Clip("Home");ambient.volume=.16f;ambient.loop=true;ambient.Play();
        checking=System.Array.Exists(System.Environment.GetCommandLineArgs(),s=>s=="-checkHome");
        InitWater();InitFood();fishPellet=grains[0].GetComponent<Renderer>().sharedMaterial;
        liquid=tools.Find("Jug/Liquid").gameObject;
        dirty=care.Find("Dirty");clumpStart=dirty.position;clumpRotation=dirty.rotation;
        if(!checking){
            var old=PlayerPrefs.GetInt("muc.day.v1",96);
            var save=PlayerPrefs.GetInt(SaveKey,(old>>6)*2048+(old&63));
            day=Mathf.Max(1,PlayerPrefs.GetInt("muc.day",save>>11));
            int flags=PlayerPrefs.GetInt("muc.flags",save&2047);
            done=flags&65503;morning=(flags&32)!=0;outingMinutes=(flags>>16)&255;
        }
        InitCatLife();InitCoat();InitRoomActions();InitStreet();InitCharacter();InitFingers();InitSwimming();
        QualitySettings.vSyncCount=0;Application.targetFrameRate=60;
        SetCursor(true);Refresh();
        if(!morning)Play("Hello");
        Play("Street",.12f);Say(morning?"Mực còn ngủ. Cà phê ở bếp, bể cá ở cạnh giường.":"Mực đang đợi. Lại gần và nhìn xuống để vuốt ve.",5);
        if(!checking)Menu(true);
        else if(System.Environment.GetCommandLineArgs().Contains("-frames"))StartCoroutine(CheckFrames());
        else if(System.Environment.GetCommandLineArgs().Contains("-pairTest"))StartCoroutine(CheckPair());
        else StartCoroutine(CheckHome());
    }
    void SetCursor(bool lockIt){Cursor.lockState=lockIt?CursorLockMode.Locked:CursorLockMode.None;Cursor.visible=!lockIt;}
    AudioClip Clip(string n)=>System.Array.Find(sounds,c=>c && c.name==n);
    void Play(string n,float gain=.68f){var c=Clip(n);if(c)fx.PlayOneShot(c,gain);}
    void Say(string msg,float length=3){note=msg;noticeUntil=Time.time+length;}
    void Refresh(){
        ResetFood(Has(1));ResetWater(Has(2));
        dirty.gameObject.SetActive(!Has(3));dirty.SetPositionAndRotation(clumpStart,clumpRotation);
        cat.gameObject.SetActive(AwakeCat&&!Roaming);nap.gameObject.SetActive(!AwakeCat);ShadowPose();
        targets[0]=!AwakeCat?new(-1.44f,.68f,1.49f):cat.position+cat.forward*.105f+Vector3.up*.376f;
        agenda.material.SetTexture("_UnlitColorMap",morning?workday:eveningAgenda);
        dinner.SetActive(!morning);food.SetActive(!Has(9));drink.gameObject.SetActive(morning&&!Has(7));
        rug.material.SetTexture("_BaseColorMap",linen);
        rug.material.SetTextureScale("_BaseColorMap",Vector2.one*1.5625f);
        minutes=(morning?420+(Has(7)?15:0)+(Has(8)?5:0)+(Has(10)?5:0):1080+(Has(4)?150:0)+(Has(9)?35:0)+(Has(6)?5:0))+5*Enumerable.Range(0,4).Count(Has);
        minutes+=outingMinutes;
        hourHand.rotation=Quaternion.AngleAxis(-minutes*.5f,Vector3.right)*hourRest;
        minuteHand.rotation=Quaternion.AngleAxis(-minutes*6,Vector3.right)*minuteRest;
        bool night=!morning&&(Has(4)||Has(9));
        window.intensity=morning?82:night?10:51;lantern.intensity=morning?12:night?39:28;
        window.color=morning?new Color(.84f,.92f,1):night?new Color(.39f,.53f,1):new Color(.61f,.75f,1);
        sun.intensity=morning?63:night?0:47;
        sun.transform.rotation=Quaternion.LookRotation(morning?new Vector3(-.47f,-.63f,-1):new Vector3(.38f,-.44f,-1));
        sun.color=morning?new Color(1,.95f,.84f):new Color(1,.78f,.53f);
        city.SetTexture("_UnlitColorMap",skies[morning?0:night?2:1]);
        city.SetColor("_UnlitColor",morning?new Color(1.72f,1.74f,1.8f):night?new Color(1.46f,1.66f,2.1f):new Color(1.78f,1.66f,1.57f));
        RefreshStreet();
        environment.skyType.value=outside?(int)SkyType.HDRI:0;
        hd.clearColorMode=outside?HDAdditionalCameraData.ClearColorMode.Sky:HDAdditionalCameraData.ClearColorMode.Color;
        if(outside){
            sun.intensity=night?2:morning?52:35;
            sky.exposure.Override(night?-.15f:morning?3.4f:2.85f);
            sun.transform.rotation=Quaternion.LookRotation(new Vector3(-.52f,-1,.32f));
        }else RoomLights();
        if(!checking&&!Guest){
            PlayerPrefs.SetInt("muc.day",day);
            PlayerPrefs.SetInt("muc.flags",done|(morning?32:0)|(outingMinutes<<16));PlayerPrefs.Save();
        }
    }
    bool Clear(Vector3 p){
        if(outside)return StreetClear(p);
        if(Mathf.Abs(p.x)>2.26f || Mathf.Abs(p.z)>2.76f)return false;
        var d=p-cat.position;d.y=0;var before=transform.position-cat.position;before.y=0;
        if(AwakeCat&&d.sqrMagnitude<.105f&&d.sqrMagnitude<before.sqrMagnitude)return false;
        foreach(var rect in furniture)if(rect.Contains(new Vector2(p.x,p.z)))return false;
        return true;
    }
    int FindFocus(){
        if(outside)return StreetFocus();
        float best=.84f;int hit=-1;
        for(int i=0;i<targets.Length;i++){
            if(!Available(i))continue;
            Vector3 d=targets[i]-transform.position;
            if(new Vector2(d.x,d.z).magnitude>(i==13?1.95f:i is 4 or 15 or 16?1.85f:1.45f))continue;
            float score=Vector3.Dot(transform.forward,d.normalized);
            if(score>best){hit=i;best=score;}
        }
        return hit;
    }
    void Update(){
        TickPair();
        if(!enabled)return;
        if(!paused&&!checking&&active<0&&(Input.GetKeyDown(KeyCode.Tab)||reading&&Input.GetKeyDown(KeyCode.Escape))){
            reading=!reading;Time.timeScale=reading&&!Online?0:1;SetCursor(!reading);return;
        }
        if(!reading&&!checking&&Input.GetKeyDown(KeyCode.Escape)&&active<0){
            if(link!=null&&!paired)LeaveRoom("Đã hủy kết nối.");else Menu(!paused);
            return;
        }
        if((reading||paused)&&!Online)return;
        if(Input.GetKeyDown(KeyCode.F2)){
            hd.allowDynamicResolution=!hd.allowDynamicResolution;
            Say(hd.allowDynamicResolution&&HDDynamicResolutionPlatformCapabilities.DLSSDetected?"DLSS • Chất lượng":"TAA • Độ phân giải gốc");
        }
        if(Input.GetKeyDown(KeyCode.H))hide=!hide;
        float t=Time.time;
        if(!riding){
            if(outside)UpdateStreet();
            else{
                if(!Guest){
                    if(morning&&(!checking||exerciseCat))WakeUp();
                    if(!jumping)TickCatLife();
                }
                if(AwakeCat){
                    eyeLight.position=cat.position+cat.forward*.482f+cat.right*.16f+Vector3.up*.53f;
                    rimLight.position=cat.position-cat.forward*.54f+cat.right*.55f+Vector3.up*.92f;
                }else nap.localScale=Vector3.Scale(sleepingScale,new Vector3(1,1,1+.02f*Mathf.Sin(t*2.6f)));
                foreach(var fan in fans)fan.Rotate(fan.name.StartsWith("RotorTop")?Vector3.up:Vector3.right,390*Time.deltaTime,Space.World);
            }
            Swim(outside);
        }
        Vector3 gaze=cat.InverseTransformPoint(transform.position);
        float angle=Mathf.Clamp(Mathf.Atan2(gaze.x,gaze.z)*Mathf.Rad2Deg,-43,43);
        float listen=Mathf.Pow(Mathf.Max(0,Mathf.Cos(t*.64f)),12);
        seatedTail.SetBlendShapeWeight(curlKey,Mathf.Clamp01(.32f+.25f*Mathf.Sin(t*1.45f)+.41f*pet+.21f*listen)*100);
        float slow=Mathf.Clamp01(1-Mathf.Abs(Mathf.Repeat(t,5.17f)-3.8f)/.19f);
        face.SetBlendShapeWeight(blink,Mathf.Max(slow,pet*.92f)*100);
        face.SetBlendShapeWeight(ear,Mathf.Max(pet*.54f,Mathf.Max(0,1-Mathf.Abs(Mathf.Repeat(t,7.3f)-2.2f)*5))*83);
        head.localRotation=Quaternion.Slerp(head.localRotation,Quaternion.Euler(5+pet*9+Mathf.Sin(t*1.6f)*2,angle*(1-pet),Mathf.Sin(t*.97f)*3-pet*8+listen*11)*restHead,Time.deltaTime*5);
        tail.localRotation=Quaternion.AngleAxis(Mathf.Sin(t*(active==0?3:1.2f))*9,Vector3.up)*restTail;
        cat.localScale=new Vector3(1,1+.006f*Mathf.Sin(t*3),1);
        if(active>=0&&!observing||checking||paused||reading||pending)return;
        yaw+=Input.GetAxisRaw("Mouse X")*2.2f;pitch=Mathf.Clamp(pitch-Input.GetAxisRaw("Mouse Y")*2.1f,-78,86);
        transform.rotation=Quaternion.Euler(pitch,yaw,0);
        var move=Quaternion.Euler(0,yaw,0)*Vector3.ClampMagnitude(new Vector3(Input.GetAxisRaw("Horizontal"),0,Input.GetAxisRaw("Vertical")),1);
        var p=transform.position;var step=move*(Mathf.Min(.05f,Time.deltaTime)*1.75f);
        if(Clear(p+Vector3.right*step.x))p.x+=step.x;
        if(Clear(p+Vector3.forward*step.z))p.z+=step.z;
        float moved=(p-transform.position).magnitude;
        walked+=moved;bob+=moved*5;
        if(walked>=.67f){
            walked-=.67f;footstep.pitch=Random.Range(.93f,1.06f);
            footstep.PlayOneShot(Clip(Mathf.Abs(p.x)<.845f&&Mathf.Abs(p.z+.18f)<1.09f?"Rug":"Oak"),Input.GetKey(KeyCode.C)?.23f:.53f);
        }
        p.y=Mathf.Lerp(p.y,(Input.GetKey(KeyCode.C)?.78f:female?1.49f:1.59f)+Mathf.Sin(bob)*.012f,Time.deltaTime*9);
        transform.position=p;focus=FindFocus();
        if(!outside&&Input.GetKeyDown(KeyCode.F))RequestAction(Recall);
        else if(Input.GetKeyDown(KeyCode.Q)&&focus==0&&AwakeCat)RequestAction(11);
        else if(Input.GetKeyDown(KeyCode.Q)&&focus==6)RequestAction(20);
        else if((Input.GetKeyDown(KeyCode.E)||Input.GetMouseButtonDown(0))&&focus!=-1)RequestAction(focus==6&&!morning?20:focus);
    }
    IEnumerator Daily(int i){
        var eye=ActionEye;var transform=eye.transform;
        var pos=transform.position;var rot=transform.rotation;
        bool watch=i==0;
        var close=i switch{0=>new Vector3(-.61f,1.06f,1.21f),7=>new Vector3(1.39f,1.39f,-.63f),8=>new Vector3(-1.26f,1.37f,-.2f),_=>new Vector3(1.46f,1.47f,-2.04f)};
        var target=targets[i];var pose=Quaternion.LookRotation(target-close);
        var cupRot=cup.rotation;var startCup=cup.position;
        var palm=i==8?hand:i==7?jug:grip;
        bool sound=false;
        if(watch)Play("Purr",.33f);
        for(float t=0;t<1;t+=Time.deltaTime/(watch?5.6f:4.4f)){
            handPhase=t;
            float view=Mathf.SmoothStep(0,1,Mathf.Min(t,1-t)*4.7f);
            float reach=Mathf.SmoothStep(0,1,(Mathf.Min(t,1-t)-.15f)*7);
            transform.SetPositionAndRotation(Vector3.Lerp(pos,close,view),Quaternion.Slerp(rot,pose,view));
            eye.fieldOfView=Mathf.Lerp(64,watch?36:i==8?46:53,view);
            if(watch){yield return null;continue;}
            palm.gameObject.SetActive(!observing&&reach>.01f);
            Vector3 offset=transform.TransformDirection(new Vector3(.22f,-.4f,-.25f))*(1-reach);
            if(!sound&&t>.29f){Play(i==7?"Bowl":i==8?"Bag":"Switch",.28f);sound=true;}
            if(i==7){
                float lift=Mathf.SmoothStep(0,1,(Mathf.Min(t,1-t)-.29f)*5.8f);
                var turn=Quaternion.Euler(0,0,27*lift);
                var center=Vector3.Lerp(startCup,close+pose*new Vector3(.000f,-.044f,.287f),lift);
                cup.SetPositionAndRotation(center,turn*cupRot);
                drink.SetPositionAndRotation(center,turn*cupRot);
                drink.gameObject.SetActive(t<.43f);
                var wrist=turn*Quaternion.Euler(0,84,0);
                palm.SetPositionAndRotation(center+turn*new Vector3(0,0,-.059f)-wrist*new Vector3(-.05f,-.025f,.076f)+offset,wrist*restHand);
            }else if(i==8){
                var point=new Vector3(-2.105f,1.35f,-.065f+.04f*Mathf.Sin(25*t));
                var wrist=Quaternion.Euler(20,-126,9);
                hand.SetPositionAndRotation(point-wrist*new Vector3(0,-.032f,.17f)+offset,wrist*restHand);
                feeding=Mathf.SmoothStep(0,1,(t-.3f)*5)*Mathf.SmoothStep(0,1,(1-t)*4);
                for(int k=0;k<grains.Length;k++){
                    float u=(t-.31f-.014f*k)*4;
                    grains[k].gameObject.SetActive(u>=0&&u<1);
                    grains[k].localScale=Vector3.one*.005f;
                    grains[k].position=new Vector3(-2.1f-.055f*u,1.31f-.18f*Mathf.Min(u*2,1)-.07f*u,.065f*Mathf.Sin(k));
                }
            }else{
                float bite=Mathf.Pow(Mathf.Sin(Mathf.Clamp01((t-.29f)/.45f)*Mathf.PI*2),2);
                var point=Vector3.Lerp(new Vector3(1.985f,.971f,-1.956f),close+pose*new Vector3(.075f,-.055f,.39f),bite)+offset;
                var turn=Quaternion.Euler(39-16*bite,-38,-6);
                var pivot=point-turn*Vector3.forward*.14f;
                chopsticks.gameObject.SetActive(reach>.01f);
                restSticks.SetActive(reach<=.01f);
                rice.gameObject.SetActive(t>.29f&&t<.74f&&bite<.97f&&Mathf.Repeat((t-.29f)/.225f,1)<.5f);
                rice.position=point;
                chopsticks.SetPositionAndRotation(pivot,turn);
                var wrist=turn*Quaternion.Euler(0,84,0);
                palm.SetPositionAndRotation(pivot-wrist*new Vector3(-.05f,-.025f,.076f),wrist*restHand);
                if(t>.7f)food.SetActive(false);
            }
            yield return null;
        }
        if(watch){
            transform.SetPositionAndRotation(pos,rot);eye.fieldOfView=64;active=-1;
            Say("Mực khẽ rừ rừ. Để cậu ấy ngủ thêm chút nữa.");yield break;
        }
        if(i==7){cup.SetPositionAndRotation(startCup,cupRot);drink.SetPositionAndRotation(startCup,cupRot);Play("Bowl",.18f);}
        if(i==9){restSticks.SetActive(true);rice.gameObject.SetActive(false);}
        if(i==8)foreach(var g in grains){g.gameObject.SetActive(false);g.localScale=new(.016f,.011f,.014f);}
        feeding=0;eye.fieldOfView=64;palm.gameObject.SetActive(false);chopsticks.gameObject.SetActive(false);
        if(i==8&&!morning)done|=1<<6;
        transform.SetPositionAndRotation(pos,rot);done|=1<<i;Refresh();active=-1;
        Say(i==7?"Cà phê xong. Hôm nay làm ở nhà hay đến văn phòng?":i==8?"Đàn cá đã ăn xong.":"Cơm canh nóng. Giờ có thể ngồi chơi với Mực.");
    }
    Material fishPellet;
    GameObject liquid;
    Transform dirty;
    Vector3 clumpStart;
    Quaternion clumpRotation;
    static float Ease(float t,float a,float b)=>Mathf.SmoothStep(0,1,(t-a)/(b-a));
    void Sift(float u,Vector3 approach,out Quaternion rotation,out Vector3 pivot){
        float dig=Ease(u,.235f,.396f),lift=Ease(u,.39f,.52f);
        float shake=Ease(u,.485f,.525f)*(1-Ease(u,.61f,.665f)),sway=Mathf.Sin(151*u)*shake;
        float transfer=Ease(u,.639f,.791f),tip=Ease(u,.778f,.842f)*(1-Ease(u,.887f,.964f));
        Vector3 basket=clumpStart+new Vector3(.119f,.136f,-.039f)*(1-dig);
        basket.y=Mathf.Lerp(.302f,.143f,Ease(u,.198f,.313f))+.164f*lift+.009f*sway;
        basket.z+=.013f*shake*Mathf.Cos(151*u);
        var bin=new Vector3(-1.96f,.25f,-2.405f);
        basket=Vector3.Lerp(basket,bin+new Vector3(.019f,.106f,.012f),transfer);
        basket.y+=.064f*Mathf.Sin(Mathf.PI*transfer);
        rotation=Quaternion.Euler(24+8*dig-35*lift+7*sway+76*tip, -68+transfer*14,4*sway+4*tip);
        pivot=basket-rotation*new Vector3(0,-.005f,.095f)+approach;
        if(u>.39f){
            float drop=Ease(u,.803f,.861f);
            var load=basket+rotation*new Vector3(0,.022f,.033f*tip);
            dirty.position=Vector3.Lerp(load,bin-Vector3.up*.178f,drop*drop);
            dirty.rotation=rotation*Quaternion.Euler(106*drop,0,0)*clumpRotation;
            dirty.gameObject.SetActive(drop<1);
        }
        for(int j=0;j<grains.Length;j++){
            var g=grains[j];
            float f=(u-.462f-.012f*j)*5;
            g.gameObject.SetActive(f>=0&&f<1);
            if(f<0||f>=1)continue;
            float a=Mathf.Repeat(f*5,1);
            var start=basket+rotation*new Vector3((j%8-3.5f)*.009f,0,Mathf.Sin(j*23+Mathf.Floor(f*5))*.038f);
            g.position=new Vector3(start.x+.008f*a,Mathf.Lerp(start.y,.157f,a*a),start.z+.015f*a*Mathf.Sin(j));
            g.localScale=Vector3.one*(.0033f+.0015f*(j%3));
        }
    }
    IEnumerator HighFive(){
        var eye=ActionEye;var transform=eye.transform;
        var start=transform.position;var rot=transform.rotation;
        var front=cat.rotation*Quaternion.Euler(0,180,0);
        var close=cat.position+front*new Vector3(.06f,.355f,-.81f);
        var look=Quaternion.LookRotation(cat.position+Vector3.up*.237f-close);
        bool hit=false;
        for(float t=0;t<1;t+=Time.deltaTime/3.75f){
            handPhase=t;
            float view=Ease(t,0,.24f)*(1-Ease(t,.8f,1)),reach=Ease(t,.24f,.47f)*(1-Ease(t,.64f,.79f));
            float raise=Ease(t,.18f,.43f)*(1-Ease(t,.67f,.86f));
            seatedBody.SetBlendShapeWeight(pawKey,100*raise);
            transform.SetPositionAndRotation(Vector3.Lerp(start,close,view),Quaternion.Slerp(rot,look,view));
            eye.fieldOfView=Mathf.Lerp(64,47,view);
            hand.gameObject.SetActive(!observing&&reach>.005f);
            var wrist=front*Quaternion.Euler(-32,-34,166);
            var pad=cat.position+front*new Vector3(.095f,.145f,-.239f);
            hand.SetPositionAndRotation(pad+front*new Vector3(.22f,-.19f,-.23f)*(1-reach)-wrist*new Vector3(-.009f,-.032f,.173f),wrist*restHand);
            if(!hit&&reach>.98f){Play("Mrrp",.42f);hit=true;}
            yield return null;
        }
        transform.SetPositionAndRotation(start,rot);eye.fieldOfView=64;
        hand.gameObject.SetActive(false);seatedBody.SetBlendShapeWeight(pawKey,0);active=-1;
        Say("Giỏi lắm, Mực!");
    }
    IEnumerator Interact(int i){
        var eye=ActionEye;var transform=eye.transform;
        if(i>=20||i==6&&!morning){yield return Outing(i==6?20:i);yield break;}
        if(i>=12){yield return UseRoom(i);yield break;}
        active=i;focus=-1;noticeUntil=0;
        if(AwakeCat&&i is 0 or 11){
            var toward=Vector3.ProjectOnPlane(transform.position-cat.position,Vector3.up);
            if(cat.position.x<-1.3f)toward.x=Mathf.Max(.6f,toward.x);
            if(toward.sqrMagnitude>.001f){
                var facing=Quaternion.LookRotation(toward);
                while(Quaternion.Angle(cat.rotation,facing)>.5f){
                    cat.rotation=Quaternion.RotateTowards(cat.rotation,facing,Time.deltaTime*245);
                    ShadowPose();
                    targets[0]=cat.position+cat.forward*.105f+Vector3.up*.376f;
                    yield return null;
                }
            }
        }
        if(i is 1 or 2&&(visit is 1 or 2||cat.position.x<-.96f&&Mathf.Abs(cat.position.z+.86f)<.52f))
            CatTrip(0,new(-1.01f,FloorY,i==1?-1.63f:-.22f));
        if(i==11){yield return HighFive();yield break;}
        if(i is 7 or 8 or 9||i==0&&!AwakeCat){yield return Daily(i);yield break;}
        bool plant=i==10;
        int task=i;
        if(plant)i=2;
        bool remote=i==4&&morning;
        Vector3 from=transform.position,at=targets[task];
        if(plant)at+=new Vector3(.015f,0,-.041f);
        Quaternion rot=transform.rotation;
        bool skip=i>=5;
        Vector3 close=i switch{
            0=>cat.position+cat.forward*.68f-cat.right*.075f+Vector3.up*.491f,4=>new(1.196f,1.22f,1.558f),5=>from,6=>from,
            3=>at+new Vector3(.63f,.52f,-.25f),
            _=>at+(plant?new Vector3(-.068f,.38f,-.59f):new Vector3(.49f,.397f,-.145f))};
        Quaternion pose=Quaternion.LookRotation((i==4?new Vector3(2.2f,.974f,1.57f):i==0?cat.position+Vector3.up*.323f:at)-close);
        float duration=i switch{0=>4.45f,1=>4.3f,2=>4.8f,3=>5.9f,4=>4.8f,5 or 6=>2.2f,_=>3.55f};
        bool played=false,accent=false;
        int strokes=0;
        if(i==1)Play("Bag",.5f);
        if(i==5)Play("Switch",.24f);
        var palm=i switch{1 or 3=>grip,2=>jug,4=>typing,_=>hand};
        Vector3 hold=new(-.05036528f,-.025f,.07567919f);
        float lean=i==0?.085f:.045f;
        float lens=i==0?49:54;
        bool usingTool=i>=1 && i<=3;
        if(usingTool){
            foreach(Transform tool in tools)tool.gameObject.SetActive(tool.name==(i==1?"Scoop":i==2?"Jug":"Sieve"));
            if(i==3)foreach(var g in grains)g.GetComponent<Renderer>().sharedMaterial=care.Find("Grain").GetComponent<Renderer>().sharedMaterial;
        }

        for(float elapsed=0;elapsed<duration;elapsed+=Time.deltaTime){
            float u=handPhase=elapsed/duration;
            float reach=Mathf.SmoothStep(0,1,Mathf.Min(u,1-u)*4.6f);
            float extend=Mathf.SmoothStep(0,1,(Mathf.Min(u,1-u)-.12f)*6.3f);
            if(i==3){
                reach=Ease(u,0,.19f)*(1-Ease(u,.913f,1));
                extend=Ease(u,.084f,.22f)*(1-Ease(u,.871f,.97f));
                var look=Vector3.Lerp(at,new Vector3(-1.96f,.285f,-2.37f),Ease(u,.602f,.795f));
                pose=Quaternion.LookRotation(look-close);
            }
            if(skip)fade=Mathf.SmoothStep(0,1,u*3.5f);
            else{
                transform.position=Vector3.Lerp(from,close,reach)+Vector3.up*(lean*4*reach*(1-reach)+.003f*reach*Mathf.Sin(4.5f*elapsed));
                transform.rotation=Quaternion.Slerp(rot,pose,reach);
                eye.fieldOfView=Mathf.Lerp(64,lens,reach);
                if(!observing)focusLens.farFocusStart.value=Mathf.Lerp(7,i==4?1.22f:.83f,reach);
                if(!observing)focusLens.farFocusEnd.value=Mathf.Lerp(220,i==4?4.5f:4.2f,reach);
                palm.gameObject.SetActive(!observing&&extend>.001f);
                var approach=transform.TransformDirection(usingTool?new Vector3(.37f,-.14f,-.43f):new Vector3(.27f,-.45f,-.29f))*(1-extend);
                float wave=Mathf.Sin((u-.27f)*Mathf.PI*8);
                if(i==0){
                    pet=extend*(.62f+.33f*wave);
                    if(strokes<2&&u>.285f+strokes*.25f){Play("Stroke",.23f);strokes++;}
                }
                Vector3 tip=head.TransformPoint(new Vector3(.014f,-.033f+.025f*wave,.101f+.005f*wave));
                var wrist=cat.rotation*Quaternion.Euler(16+wave*4,143+wave*4,2);
                if(usingTool){
                    float tilt=Ease(u,.245f,.432f)*(1-Ease(u,.692f,.814f));
                    var toolRot=Quaternion.Euler(tilt*(i==1?65:55)+wave*2,(plant?242:145)+wave*3,3+wave*2);
                    var mouth=at+approach+new Vector3(.012f*wave,(plant?.099f:.125f)+.008f*wave,.007f*Mathf.Cos(14*u));
                    Vector3 pivot;
                    if(i==3)Sift(u,approach,out toolRot,out pivot);
                    else if(i==1){
                        pivot=mouth-toolRot*new Vector3(0,.006f,.132f);
                        PourFood(mouth,toolRot,u);
                    }else{
                        pivot=mouth-toolRot*new Vector3(0,.046f,.135f);
                        PourWater(mouth,Vector3.ProjectOnPlane(toolRot*Vector3.forward,Vector3.up).normalized,u,plant);
                    }
                    tools.gameObject.SetActive(extend>.001f);
                    tools.SetPositionAndRotation(pivot,toolRot*Quaternion.Euler(0,180,0));
                    if(i==2)FillJug(mouth,toolRot,u);
                    wrist=toolRot*Quaternion.Euler(0,0,i==3?Mathf.Lerp(206,170,Ease(u,.65f,.81f)):0)*Quaternion.Euler(0,84,0);
                    palm.SetPositionAndRotation(pivot-wrist*hold,wrist*restHand);
                }else if(i==4){
                    report.SetActive(u>.19f);
                    left.gameObject.SetActive(!observing&&extend>.001f);
                    var rest=Quaternion.Euler(0,90,0)*restHand;
                    typing.SetPositionAndRotation(new Vector3(1.762f,.853f,1.515f)+approach,rest);
                    left.SetPositionAndRotation(new Vector3(1.762f,.853f,1.66f)+transform.TransformDirection(new Vector3(-.27f,-.45f,-.29f))*(1-extend),rest);
                    float beat=elapsed*7.5f;
                    for(int digit=0;digit<5;digit++){
                        float press=100*Mathf.Sin(Mathf.Repeat(beat,1)*Mathf.PI)*extend;
                        int key=Mathf.FloorToInt(beat)*3%5;
                        rightKeys.SetBlendShapeWeight(digit,key==digit&&(int)beat%2==0?press:0);
                        leftKeys.SetBlendShapeWeight(digit,key==digit&&(int)beat%2!=0?press:0);
                    }
                }else palm.SetPositionAndRotation(tip-wrist*new Vector3(-.009f,-.032f,.173f)+approach,wrist*restHand);
            }
            if(!played&&u>(i is 1 or 2?.34f:i==3?.266f:.2f)){Play(i==5?"Sheets":cues[i],i==5?.42f:.68f);played=true;}
            if(!accent&&u>.72f){
                if(i==1)Play("Bowl",.31f);
                if(i==2)Play("Drop",.28f);
                if(i==0)Play("Mrrp",.14f);
                accent=true;
            }
            yield return null;
        }
        if(i==3)foreach(var g in grains){g.gameObject.SetActive(false);g.GetComponent<Renderer>().sharedMaterial=fishPellet;}
        if(i==6){
            yield return Ride(true);
            yield return Ride(false);
        }
        if(remote){morning=false;Play("Hello");}
        else if(i<5&&!(i==0&&morning))done|=1<<task;
        if(remote||i==5||i==6)outingMinutes=0;
        if(i==5){morning=true;done=0;day++;from=new(-.43f,1.46f,1.38f);yaw=174;pitch=12;}
        if(i==6){morning=false;from=new(0,1.54f,-2.15f);yaw=0;pitch=24;Play("Street",.12f);Play("Hello");}
        if(remote||i is 5 or 6){morningAwake=jumping=false;wakeClock=0;ResetCatLife();}
        pet=0;eye.fieldOfView=64;focusLens.farFocusStart.value=7;focusLens.farFocusEnd.value=220;
        palm.gameObject.SetActive(false);left.gameObject.SetActive(false);tools.gameObject.SetActive(false);report.SetActive(false);transform.position=from;
        transform.rotation=skip?Quaternion.Euler(pitch,yaw,0):rot;
        Refresh();
        if(!checking&&!Guest&&task is 1 or 2)CatTrip(task,new(-1.45f,FloorY,targets[task].z));
        if(skip)for(float u=0;u<1;u+=Time.deltaTime/.65f){fade=Mathf.SmoothStep(1,0,u);yield return null;}
        fade=0;active=-1;
        Say(plant?"Đất đã đủ ẩm. Nắng vừa tới bậu cửa.":remote?"Tan ca tại nhà. Mực đã dậy.":i switch{5=>"07 giờ sáng. Mực đang ngủ trên giường.",6=>"Tan ca. Mực nghe tiếng mở cửa.",4=>"Bản thử đã chạy. Mực trong game cũng biết lim dim rồi.",0=>"Mực rúc đầu vào lòng bàn tay.",1=>"Đã đổ hạt vào bát.",2=>"Nước sạch cho Mực.",_=>"Khay cát đã sạch."});
    }
    string Next(){
        if(outside)return !Has(11)?"Tiệm Mực · bên trái":!Has(13)?"Hồ koi · cuối phố":HasOrange?"Ăn cam ở ghế gỗ":"Sảnh An Bình · lên tầng 5";
        if(morning)return !Has(7)?"Cà phê ở bếp · tùy chọn":!Has(8)?"Cho cá ăn · cạnh giường":!Has(10)?"Tưới cây · bên cửa sổ":"Đi làm hoặc ngồi vào bàn";
        string[] tasks={"Chào Mực · F để gọi","Đổ hạt vào bát cạnh tường","Rót nước vào bát bên cạnh","Dọn khay cát gần cửa"};
        for(int i=0;i<4;i++)if(!Has(i))return tasks[i];
        return !Has(9)?"Ăn tối ở bếp hoặc đi ngủ":Available(4)?"Thử bản game hoặc đi ngủ":"Đến giường nghỉ ngơi";
    }
    void OnGUI(){
        float scale=Screen.height/900f,w=Screen.width/scale;
        GUI.matrix=Matrix4x4.Scale(new Vector3(scale,scale,1));
        void Box(float x,float y,float width,float height,float a){
            GUI.color=new Color(.045f,.06f,.069f,a);GUI.DrawTexture(new Rect(x,y,width,height),Texture2D.whiteTexture);GUI.color=Color.white;
        }
        void Text(float x,float y,string s,int size,bool centered=false){
            var style=new GUIStyle(GUI.skin.label){fontSize=size,alignment=centered?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft};
            style.normal.textColor=new Color(1,.975f,.91f);
            GUI.Label(new Rect(x,y,centered?w:630,38),s,style);
        }
        if(reading){
            Box(0,0,w,900,.8f);
            DrawJournal(w);
            var entry=morning?"Ra cửa đến văn phòng hoặc ngồi vào bàn làm việc tại nhà.":
                Available(5)?"Mực đã được chăm xong. Giờ mình có thể nghỉ ngơi.":Next();
            Text(0,820,$"Ngày {day}     ·     {(int)minutes/60:00}:{(int)minutes%60:00}     ·     {entry}",20,true);
        }else if(paused){
            DrawMenu(w);
        }else if(!hide&&active<0){
            Box(29,29,364,90,.63f);
            Text(49,36,$"NGÀY  {day:00}     /     {(int)minutes/60:00}:{(int)minutes%60:00}     •     {(outside?Budget.ToString("N0")+" đ":PlayerName.ToUpperInvariant())}",16);
            Text(49,71,Next(),19);
            if(paired){Box(w-246,29,217,45,.66f);Text(w-228,32,"2 / 2     •     "+(partner.female?"Linh":"An")+" cùng chơi",17);}
            GUI.DrawTexture(new Rect(w/2-2,448,4,4),Texture2D.whiteTexture);
            if(focus>=0){Box(w/2-144,492,288,44,.7f);Text(0,495,"E     "+Verb(focus),19,true);}
            if(focus==6&&morning||focus==0&&AwakeCat){
                Box(w/2-144,538,288,42,.66f);Text(0,540,focus==6?"Q     Xuống tầng 1":"Q     Chạm chân Mực",18,true);
            }
            if(Time.time<noticeUntil){Box(w/2-300,777,600,47,.72f);Text(0,781,note,19,true);}
            Text(38,844,outside?"E   Tương tác       Sảnh An Bình   Tầng 5       Esc   Menu":"E   Tương tác       F   Gọi Mực       Q   Thang máy ở cửa       C   Cúi       Tab   Nhật ký       Esc   Menu",15);
        }
        if(fade>0){
            Box(0,0,w,900,fade);
            if(fade>.95f&&active is 5 or 6)Text(0,430,active==5?"Một đêm yên tĩnh":"08:00    /    Văn phòng     •     18:00    /    Về nhà",25,true);
        }
    }
    System.Action film;
    void LateUpdate(){
        CoatDistance();
        TickFingers();
        if(!checking||!eye.targetTexture||active<0&&!exerciseCat)return;
        eye.Render();film?.Invoke();
    }
    IEnumerator CheckHome(){
        string[] args=System.Environment.GetCommandLineArgs();
        string role=args.Contains("-cat")?"cat":args.Contains("-care")?"care":args.Contains("-day")?"day":"full";
        int round=Enumerable.Range(1,15).FirstOrDefault(n=>args.Contains("-r"+n));
        string path=Path.GetFullPath($"Art/QA/R{round}/{role}");
        Directory.CreateDirectory(path);
        int start=role=="care"?1:role=="day"?4:0;
        int end=role=="care"?4:role=="cat"?1:7;
        bool everyday=role=="full"&&round>=5&&(round<=8||round>=14);
        morning=everyday;done=(1<<start)-1;Refresh();
        if(round>=12&&round!=13)Time.timeScale=1.6f;
        if(round==13)Time.captureFramerate=24;
        Debug.Log($"MUC round={round} case={role} face={face.sharedMesh.blendShapeCount} fingers={rightKeys.sharedMesh.blendShapeCount}+{leftKeys.sharedMesh.blendShapeCount} fish={fish.Length} fans={fans.Length} audio={sounds.Length}");
        var rt=new RenderTexture(1600,900,24,RenderTextureFormat.ARGB32){useDynamicScale=true};
        eye.targetTexture=rt;
        var img=new Texture2D(1600,900,TextureFormat.RGB24,false);
        if(round==13){
            int frame=0;
            var folder=Path.Combine(path,"Motion");Directory.CreateDirectory(folder);
            film=()=>{
                if(active is not (0 or 1 or 2 or 3 or 11 or 22 or 24)&&!exerciseCat)return;
                RenderTexture.active=rt;img.ReadPixels(new Rect(0,0,1600,900),0,0,false);
                RenderTexture.active=null;
                File.WriteAllBytes(Path.Combine(folder,$"{frame++:D4}.jpg"),img.EncodeToJPG(92));
            };
        }
        void Capture(string name){
            eye.Render();
            RenderTexture.active=rt;
            img.ReadPixels(new Rect(0,0,1600,900),0,0);img.Apply();
            File.WriteAllBytes(Path.Combine(path,name+".png"),img.EncodeToPNG());
            RenderTexture.active=null;
        }
        for(int i=0;i<35;i++){eye.Render();yield return null;}
        Debug.Log($"MUC GPU {SystemInfo.graphicsDeviceName} DLSS={HDDynamicResolutionPlatformCapabilities.DLSSDetected} native={eye.pixelWidth} rendered={HDCamera.GetOrCreate(eye).actualWidth}");
        if(round==15)shot=Capture;
        Capture("Play");
        if(round>=9&&!morning){
            transform.position=new(.09f,.355f,-.79f);transform.LookAt(new Vector3(.025f,.282f,-.085f));
            eye.fieldOfView=49;
            for(int j=0;j<12;j++){eye.Render();yield return null;}
            Capture("Portrait");
        }
        hd.allowDynamicResolution=false;
        for(int i=0;i<5;i++){eye.Render();yield return null;}
        Debug.Log("MUC TAA width="+HDCamera.GetOrCreate(eye).actualWidth);
        hd.allowDynamicResolution=true;
        yield return new WaitForSeconds(.4f);
        IEnumerator Greet(){
            transform.position=new(.15f,1.27f,-1.95f);
            exerciseCat=true;CallCat();
            yield return new WaitForSeconds(1.49f);
            transform.position=new(.86f,.52f,-1.42f);transform.LookAt(walkHead.position);
            for(int j=0;j<7;j++){eye.Render();yield return null;}
            Capture("Walk");
            transform.position=new(.15f,1.27f,-1.95f);
            for(int k=0;k<480&&Roaming;k++)yield return null;
            exerciseCat=false;
            if(Roaming||cat.position.z>-.6f){Debug.LogError("Cat recall failed "+cat.position);Application.Quit(6);yield break;}
            Debug.Log("MUC recall "+cat.position);
            transform.LookAt(targets[0]);
            var greet=StartCoroutine(Interact(11));yield return new WaitForSeconds(1.97f);Capture("Paw");yield return greet;
            ResetCatLife();Refresh();
        }
        if(round>=11&&role=="full"){
            eye.fieldOfView=64;
            if(!morning)yield return Greet();
            foreach(int id in (round==11?new[]{12,15}:new[]{12,13,14,15,16})){
                transform.position=id switch{12=>new(.59f,1.54f,-2.12f),13=>new(-.55f,1.54f,2.04f),14=>new(1.22f,1.54f,2.19f),_=>new(0,1.54f,2.04f)};
                transform.LookAt(targets[id]);
                if(!Clear(transform.position)||FindFocus()!=id){Debug.LogError("Room focus failed "+id+" got "+FindFocus());Application.Quit(7);yield break;}
                var interact=StartCoroutine(Interact(id));yield return new WaitForSeconds(id>=15?1.52f:1.16f);
                Capture("Room"+id);yield return interact;
                Debug.Log("MUC room "+id+" "+RoomVerb(id));
                yield return Interact(id);
            }
            transform.position=new(0,1.54f,-2.04f);transform.LookAt(targets[6]);
            if(FindFocus()!=6){Debug.LogError("Door missing");Application.Quit(8);yield break;}
            yield return Outing(20);
            for(int k=0;k<22;k++){eye.Render();yield return null;}
            Capture("Street");
            if(round>=13){
                foreach(string name in new[]{"Park","HomeDoor","Store"}){
                    var view=name=="Park"?new Vector3(2.3f,1.56f,-2.61f):name=="Store"?new Vector3(-4.43f,1.54f,-2.85f):new Vector3(0,1.54f,.9f);
                    var target=name=="Park"?new Vector3(7,.98f,1.58f):name=="Store"?new Vector3(-4.43f,2.04f,4.2f):new Vector3(0,1.89f,-4.18f);
                    transform.position=streetOrigin+view;transform.LookAt(streetOrigin+target);
                    for(int k=0;k<14;k++){eye.Render();yield return null;}
                    Capture(name);
                }
            }
            foreach(int id in (round==12?new[]{23,25,24,22,21}:new[]{22,23,24,25,21})){
                transform.position=streetOrigin+(id switch{21=>new Vector3(0,1.54f,-2.9f),22=>new(-5.8f,1.54f,2.9f),23=>new(-2.1f,1.54f,2.9f),24=>new(5.7f,1.54f,1),_=>new(3.65f,1.54f,2.9f)});
                transform.LookAt(streetOrigin+stops[id-21]);
                if(!Clear(transform.position)||FindFocus()!=id){Debug.LogError("Street focus failed "+id);Application.Quit(9);yield break;}
                var outing=StartCoroutine(Interact(id));
                if(id!=21){yield return new WaitForSeconds(id==25?2.2f:id==24?2.05f:1.85f);Capture("Shop"+id);}
                yield return outing;
                Debug.Log($"MUC outside={outside} id={id} VND={Budget} minutes={minutes}");
            }
            if(outside||Budget!=3000||!Has(13)||!Has(15)){Debug.LogError("Visit failed");Application.Quit(10);yield break;}
        }
        int[] route=!everyday?Enumerable.Range(start,end-start).ToArray():round switch{
            5=>new[]{7,8,6,0,1,2,3,4,9,5},
            6=>new[]{8,7,4,2,1,0,3,9,5},
            7=>new[]{6,3,8,2,1,0,5,7,4,0,2,9,1,3,5},
            _=>new[]{0,7,8,10,6,0,1,2,3,4,9,5,8,7,4,0,1,2,3,9,4,5}};
        foreach(int i in route){
            bool remote=morning&&i==4;
            bool watch=morning&&i==0;
            var expected=remote||i==6?1080:i==5?420:minutes+(watch?0:i switch{4=>150,7=>15,9=>35,_=>5});
            int flags=done;
            eye.fieldOfView=64;
            transform.position=i switch{7=>new(1.26f,1.44f,-.63f),8=>new(-1.16f,1.41f,.01f),9=>new(1.22f,1.41f,-1.94f),10=>new(.04f,1.44f,1.9f),0 when watch=>new(-.53f,1.42f,1.46f),0=>new(0,1.45f,-.85f),4=>new(.75f,1.43f,1.52f),5=>new(-.53f,1.42f,1.46f),6=>new(0,1.4f,-2),_=>targets[i]+new Vector3(.84f,1.3f,0)};
            transform.position+=Vector3.right*((round%3-1)*.09f);
            transform.LookAt(targets[i]);
            if(!Clear(transform.position)||FindFocus()!=i){Debug.LogError("Focus failed "+i);Application.Quit(2);yield break;}
            var action=StartCoroutine(Interact(i));
            if(i<5||i>=7){
                yield return new WaitForSeconds(i switch{0=>1.28f,1=>1.95f,2 or 10=>2.23f,3=>2.08f,4=>1.89f,9=>1.42f,_=>1.72f});
                for(int j=0;j<6;j++){eye.Render();yield return null;}
                Capture(watch?"Watch":remote?"Remote":"Action"+i);
                Debug.Log($"MUC action={i} active={active} hand={hand.gameObject.activeSelf||grip.gameObject.activeSelf||jug.gameObject.activeSelf||typing.gameObject.activeSelf} tool={tools.gameObject.activeSelf} blink={face.GetBlendShapeWeight(blink):F1} sun={sun.intensity} FOV={eye.fieldOfView:F1}");
                if(active!=i){Debug.LogError("Timing missed");Application.Quit(5);yield break;}
                if(round>=10&&i is 1 or 2 or 3){
                    yield return new WaitForSeconds(i==3?1.02f:.72f);
                    Capture(i==1?"Bounce":i==2?"Ripple":"Sift");
                    if(i==3){yield return new WaitForSeconds(1.65f);Capture("Bin");}
                }
            }
            yield return action;
            if(everyday&&round>=14&&day==2&&i==2){
                for(int k=0;k<420&&Roaming;k++)yield return null;
                if(Roaming||cat.position.z<-.4f){Debug.LogError("Bowl clearance failed");Application.Quit(15);yield break;}
                Debug.Log("MUC moved aside "+cat.position);
                exerciseCat=false;
            }
            Debug.Log($"MUC committed={i} day={day} morning={morning} flags={done} clock={minutes}");
            bool valid=watch?morning&&done==flags:remote||i==6?!morning&&Available(4):
                i==5?morning&&done==0:i==10?done==(flags|1<<10):Has(i);
            if(!valid||minutes!=expected||nap.gameObject.activeInHierarchy!=morning||cat.gameObject.activeInHierarchy==morning){
                Debug.LogError($"State failed {i}, expected clock={expected}");Application.Quit(4);yield break;
            }
            if(round>=14&&everyday&&i==6)yield return Greet();
            if(round>=14&&everyday&&day==2&&i==1){
                transform.position=new(-1.35f,.4f,-1.58f);
                exerciseCat=true;Wander();
                for(int k=0;k<900&&visitTime<1;k++)yield return null;
                if(visit!=1||bend<.8f){Debug.LogError("Food first failed");Application.Quit(16);yield break;}
            }
            if(round>=12&&i==2&&!morning&&Has(1)){
                transform.position=new(-1.35f,.4f,-1.58f);
                transform.LookAt(new Vector3(-1.63f,.19f,-.71f));
                exerciseCat=true;
                lastVisit=0;visit=0;Wander();
                for(int k=0;k<900&&visitTime<1.07f;k++)yield return null;
                if(bend<.8f){Debug.LogError("Mực chưa tới bát "+cat.position);Application.Quit(11);yield break;}
                for(int k=0;k<8;k++){eye.Render();yield return null;}
                Capture("Eat");Debug.Log($"MUC eat {cat.position} head={walkHead.position}");
                if(round>=13){
                    lastVisit=1;visit=0;Wander();
                    for(int k=0;k<480&&visitTime<1.07f;k++)yield return null;
                    if(visit!=2||bend<.8f){Debug.LogError("Mực chưa uống nước");Application.Quit(12);yield break;}
                    for(int k=0;k<8;k++){eye.Render();yield return null;}
                    Capture("Drink");Debug.Log($"MUC drink {cat.position} head={walkHead.position}");
                    if(round>=14&&day==1){
                        for(int k=0;k<480&&Roaming;k++)yield return null;
                        transform.position=new(-.67f,1.4f,-1.01f);transform.LookAt(targets[0]);
                        if(Roaming||FindFocus()!=0){Debug.LogError("Bowl focus failed");Application.Quit(13);yield break;}
                        var paw=StartCoroutine(Interact(11));
                        yield return new WaitForSeconds(2.65f);
                        Capture("BowlPaw");
                        if(!Clear(transform.position)||cat.forward.x<.9f||active!=11){Debug.LogError("Bowl camera failed");Application.Quit(14);yield break;}
                        Debug.Log("MUC bowl camera "+transform.position);
                        yield return paw;
                    }
                }
                exerciseCat=false;ResetCatLife();Refresh();
            }
            if(i==10){
                transform.position=new(1.53f,1.8f,1.473f);transform.LookAt(hourHand.position);
                for(int j=0;j<12;j++){eye.Render();yield return null;}
                Capture("ClockAfterWatering");
            }
            if(i==4||i==5||i==9){
                transform.SetPositionAndRotation(new Vector3(0,1.54f,-1.96f),Quaternion.Euler(21,0,0));
                for(int j=0;j<14;j++){eye.Render();yield return null;}
                Capture(i==5?"Morning":remote?"Evening":"Night");
                if(i==5){
                    transform.position=new Vector3(-.53f,1.14f,1.23f);transform.LookAt(new Vector3(-1.44f,.665f,1.49f));
                    eye.fieldOfView=38;
                    for(int j=0;j<12;j++){eye.Render();yield return null;}
                    Capture("Nap");
                }
            }
        }
        if(role=="day"||role=="full"){
            foreach(string view in new[]{"Aquarium","Setup","Tower","Photo","Clock"}){
                var target=view=="Aquarium"?new Vector3(-2.22f,1.02f,0):view=="Tower"?new Vector3(2.16f,1.026f,.86f):new Vector3(2.1f,1.027f,1.5f);
                transform.position=view=="Aquarium"?new(-1.21f,1.19f,-.23f):view=="Tower"?new(1.32f,1.30f,1.38f):new(.92f,1.31f,1.13f);
                if(view=="Photo"){target=new(-1.448f,.978f,-2.695f);transform.position=new(-1.35f,1.105f,-2.14f);}
                if(view=="Clock"){target=new(2.412f,1.996f,1.473f);transform.position=new(1.53f,1.8f,1.473f);}
                transform.LookAt(target);eye.fieldOfView=view=="Aquarium"?36:view=="Tower"?42:52;
                for(int j=0;j<16;j++){eye.Render();yield return null;}
                Capture(view);
            }
        }
        if(round==15&&everyday){
            transform.position=new(.77f,1.01f,.39f);
            transform.LookAt(new Vector3(-.87f,.51f,1.45f));eye.fieldOfView=55;
            wakeClock=25;exerciseCat=true;
            yield return new WaitForSeconds(1.32f);Capture("Hop");
            yield return new WaitForSeconds(.6f);
            float distance=0;
            for(float t=0;t<24;t+=Time.deltaTime){
                var p=cat.position;
                focus=0;
                transform.LookAt(p+Vector3.up*.238f);
                yield return null;
                distance+=Vector3.Distance(p,cat.position);
            }
            Capture("Roam");exerciseCat=false;
            Debug.Log($"MUC roam distance={distance:F2} awake={AwakeCat} sleeping={nap.gameObject.activeInHierarchy}");
            if(distance<1||!AwakeCat||nap.gameObject.activeInHierarchy){Debug.LogError("Wander failed");Application.Quit(18);yield break;}
        }
        bool pass=(everyday?morning&&day==(round<7?2:3)&&done==0:end==7?day==2&&!morning:done==(1<<end)-1)&&sounds.Length==18&&fish.Length==11&&fans.Length==7;
        film=null;shot=null;eye.targetTexture=null;rt.Release();
        Debug.Log("MUC routine "+pass);Application.Quit(pass?0:3);
    }
}






