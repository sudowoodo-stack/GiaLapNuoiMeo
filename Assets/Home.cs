using UnityEngine;
using UnityEngine.Rendering.HighDefinition;
using System.Collections;
using System.Linq;

public partial class Home : MonoBehaviour
{
    public HomeRules rules;
    public event System.Action<int> ActionCompleted;
    MomentCapture moments;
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
    bool journalOpen;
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
    Vector3[] fanAxes;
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
    AudioSource fx,music,ambient;
    float musicLevel,effectsLevel;
    void InitSound(){
        musicLevel=checking?.24f:Mathf.Clamp01(PlayerPrefs.GetFloat("muc.music",.24f));
        effectsLevel=checking?.8f:Mathf.Clamp01(PlayerPrefs.GetFloat("muc.effects",.8f));
        footstep=gameObject.AddComponent<AudioSource>();
        fx=gameObject.AddComponent<AudioSource>();
        ambient=gameObject.AddComponent<AudioSource>();
        ambient.clip=Clip("Home");
        music=gameObject.AddComponent<AudioSource>();
        music.clip=Resources.Load<AudioClip>("Evening");
        ambient.loop=music.loop=true;
        ApplyMix();
        if(ambient.clip)ambient.Play();
        if(music.clip)music.Play();
    }
    void ApplyMix(){
        fx.volume=footstep.volume=effectsLevel;
        ambient.volume=.16f*effectsLevel;
        music.volume=musicLevel;
    }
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
    int day=1,worldFlags,focus=-1,active=-1;
    // Loop 2 onboarding: call -> pet -> feed. Runtime-only, preserves existing QA saves.
    int onboardingStep; float onboardingPulseUntil,followCatUntil;
    float pitch=23,yaw,bob,noticeUntil,fade,minutes=1080;
    bool steady;
    public static float EaseView(float from,float to,float dt)=>Mathf.Lerp(from,to,1-Mathf.Exp(-10*dt));
    void Zoom(bool close){
        eye.fieldOfView=EaseView(eye.fieldOfView,close?38:64,Time.deltaTime);
    }
    bool morning,paused,hide,checking;
    string note="";
    const string SaveKey="muc.day.v2";
    SkinnedMeshRenderer seatedBody,seatedTail;
    int pawKey,curlKey,outingMinutes;
    VisualEnvironment environment;
    HDRISky sky;
    bool Has(int i)=>(worldFlags & (1<<i))!=0;
    bool Available(int i)=>i switch{
        0=>!Roaming,
        1=>!rhythm.bowl,
        2=>!rhythm.water,
        3=>!rhythm.clean,
        11=>false,>=12=>true,
        4=>morning||!Has(4),
        5=>true,
        6=>true,
        7=>morning&&!Has(7),
        8=>!Has(8),
        9=>!morning&&!Has(9),
        10=>morning&&!Has(10),
        _=>!morning&&!Has(i)};
    string Verb(int i)=>i==17?"Lau lông cho Mực":i==18?"Chơi bóng với Mực":i>=20?StreetVerb(i):i>=12?RoomVerb(i):i==6&&!morning?StreetVerb(20):i==0&&!AwakeCat?"Ngắm Mực ngủ":i==4&&morning?"Làm việc tại nhà":verbs[i];
    void Start(){
        InitLoopRuntime();
        if(!GetComponent<PerfAudit>())gameObject.AddComponent<PerfAudit>();
        eye=GetComponent<Camera>();hd=GetComponent<HDAdditionalCameraData>();
        moments=GetComponent<MomentCapture>()??gameObject.AddComponent<MomentCapture>();
        moments.outputDirectory=Application.persistentDataPath+"/MucMoments";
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
        checking=System.Array.Exists(System.Environment.GetCommandLineArgs(),s=>s=="-checkHome");
        fanAxes=fans.Select(f=>f.name.StartsWith("RotorTop")?Vector3.up:Vector3.right).ToArray();
        foreach(var light in new[]{window,lantern,GameObject.Find("Litter bounce").GetComponent<Light>()}){
            var hdLight=light.GetComponent<HDAdditionalLightData>();
            hdLight.SetShadowResolutionOverride(true);
            hdLight.SetShadowResolution(light==window?512:256);
        }
        steady=!checking&&PlayerPrefs.GetInt("muc.steady")==1;
        InitSound();
        InitWater();InitFood();fishPellet=grains[0].GetComponent<Renderer>().sharedMaterial;
        liquid=tools.Find("Jug/Liquid").gameObject;
        dirty=care.Find("Dirty");clumpStart=dirty.position;clumpRotation=dirty.rotation;
        InitCatLife();InitCoat();InitRoomActions();InitRoomProbe();InitStreet();InitCharacter();InitFingers();InitSwimming();
        if(!checking&&PlayerPrefs.GetInt("muc.balanced")==1)SetBalanced(true);
        LoadDay();
        QualitySettings.vSyncCount=0;Application.targetFrameRate=60;
        if(!checking)SetCursor(true);
        Refresh();
        if(!morning)Play("Hello");
        Play("Street",.12f);Say(morning?MorningNote():"Mực đang đợi. Mở Tab để chọn cách ở bên Mực.",5);
        if(saveMessage.Length>0)Say(saveMessage,9);
        help=!checking&&PlayerPrefs.GetInt("muc.help",0)==0;
        if(!checking)Menu(true);
        else if(System.Environment.GetCommandLineArgs().Contains("-intents"))StartCoroutine(CheckIntents());
        else if(System.Environment.GetCommandLineArgs().Contains("-hudTest"))StartCoroutine(CheckHud());
        else if(System.Environment.GetCommandLineArgs().Contains("-perfAudit"))StartCoroutine(AuditPerformance());
        else if(System.Environment.GetCommandLineArgs().Contains("-frames"))StartCoroutine(CheckFrames());
        else if(System.Environment.GetCommandLineArgs().Contains("-pairTest"))StartCoroutine(CheckPair());
        else StartCoroutine(CheckHome());
    }
    void SetCursor(bool lockIt){Cursor.lockState=lockIt?CursorLockMode.Locked:CursorLockMode.None;Cursor.visible=!lockIt;}
    AudioClip Clip(string n)=>System.Array.Find(sounds,c=>c && c.name==n);
    void Play(string n,float gain=.68f){var c=Clip(n);if(c)fx.PlayOneShot(c,gain);}
    void Say(string msg,float length=3){note=msg;noticeUntil=Time.time+length;}
    void OnboardingAction(int id){
        if(onboardingStep==0 && id==Recall){onboardingStep=1;Say("Bước 1/3 · Mực đã nghe gọi. Vuốt ve khi cậu ấy ngồi gần.",4);onboardingPulseUntil=Time.time+1.2f;return;}
        if(onboardingStep==1 && id==0){onboardingStep=2;Say("Bước 2/3 · Vuốt ve xong. Đổ hạt vào bát để cho Mực ăn.",4);onboardingPulseUntil=Time.time+1.2f;return;}
        if(onboardingStep==2 && id==1){onboardingStep=3;Say("Bước 3/3 hoàn tất · Mực đã có bữa ăn.",4);onboardingPulseUntil=Time.time+1.2f;}
    }
    void Refresh(){
        ResetFood(rhythm.bowl);ResetWater(rhythm.water);
        dirty.gameObject.SetActive(!rhythm.clean);dirty.SetPositionAndRotation(clumpStart,clumpRotation);
        cat.gameObject.SetActive(AwakeCat&&!Roaming);nap.gameObject.SetActive(!AwakeCat);ShadowPose();
        targets[0]=!AwakeCat?new(-1.44f,.68f,1.49f):cat.position+cat.forward*.105f+Vector3.up*.376f;
        agenda.material.SetTexture("_UnlitColorMap",morning?workday:eveningAgenda);
        dinner.SetActive(!morning);food.SetActive(!Has(9));drink.gameObject.SetActive(morning&&!Has(7));
        rug.material.SetTexture("_BaseColorMap",linen);
        rug.material.SetTextureScale("_BaseColorMap",Vector2.one*1.5625f);
        minutes=(morning?420+(Has(7)?15:0)+(Has(8)?5:0)+(Has(10)?5:0):1080+(Has(4)?150:0)+(Has(9)?35:0)+(Has(6)?5:0))+rhythm.elapsed;
        minutes=Mathf.Min(1439,minutes+outingMinutes);
        hourHand.rotation=Quaternion.AngleAxis(-minutes*.5f,Vector3.right)*hourRest;
        minuteHand.rotation=Quaternion.AngleAxis(-minutes*6,Vector3.right)*minuteRest;
        RefreshStreet();
        environment.skyType.value=outside?(int)SkyType.HDRI:0;
        hd.clearColorMode=outside?HDAdditionalCameraData.ClearColorMode.Sky:HDAdditionalCameraData.ClearColorMode.Color;
        // The work shift and overnight transitions happen behind the fade.
        if(lightTime<0||Mathf.Abs(lightTime-minutes)>300)lightTime=minutes;
        SetAtmosphere(lightTime);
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
        TickLoopRuntime();
        TickPair();
        if(!enabled)return;
        if(saveReady&&!Guest&&Time.unscaledTime>=saveAt)SaveDay();
        if(!paused&&!checking&&(active<0||reading)){
            if(Input.GetKeyDown(KeyCode.J)){
                sleepUntil=0;
                if(!reading)OpenBag(true);
                journalOpen=!journalOpen;
                return;
            }
            if(Input.GetKeyDown(KeyCode.Tab)||reading&&Input.GetKeyDown(KeyCode.Escape)){
                sleepUntil=0;OpenBag(!reading);
                return;
            }
        }
        if(!reading&&!checking&&Input.GetKeyDown(KeyCode.Escape)&&(active<0||paused)){
            sleepUntil=0;
            if(link!=null&&!paired)LeaveRoom("Đã hủy kết nối.");else Menu(!paused);
            return;
        }
        if((reading||paused)&&!Online)return;
        if(!checking&&!paused&&!reading&&Input.GetKeyDown(KeyCode.F1)){
            help=!help;hide=false;
            PlayerPrefs.SetInt("muc.help",help?0:1);
        }
        if(Input.GetKeyDown(KeyCode.F2)){
            hd.allowDynamicResolution=!hd.allowDynamicResolution;
            Say(hd.allowDynamicResolution&&HDDynamicResolutionPlatformCapabilities.DLSSDetected?"DLSS • Chất lượng":"TAA • Độ phân giải gốc");
        }
        if(Input.GetKeyDown(KeyCode.H))hide=!hide;
        if(!checking&&!paused&&!reading&&Input.GetKeyDown(KeyCode.F3)){
            SetBalanced(!balancedGraphics);
            PlayerPrefs.SetInt("muc.balanced",balancedGraphics?1:0);
            Say(balancedGraphics?"Đồ họa · Cân bằng":"Đồ họa · Chi tiết cao");
        }
        else if(!checking&&!paused&&!reading&&Input.GetKeyDown(KeyCode.P)){
            var path=moments.Capture("Muc_"+Time.frameCount,eye);
            Say("Đã lưu khoảnh khắc vào album.",4);
            Debug.Log("MUC moment "+path);
        }
        float t=Time.time;
        if(!Guest&&!checking)needs.Tick(Time.deltaTime,!AwakeCat||state==CatState.Sleep,Roaming);
        if(!riding){
            if(lightTime!=minutes&&active is not (15 or 16)){
                lightTime=Mathf.MoveTowards(lightTime,minutes,Time.deltaTime*62);
                SetAtmosphere(lightTime);
            }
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
                for(int i=0;i<fans.Length;i++)fans[i].Rotate(fanAxes[i],390*Time.deltaTime,Space.World);
            }
            Swim(outside);
        }
        if(!outside&&!riding&&AwakeCat&&!Roaming&&(!distant||active>=0))AnimateSeated(t);
        if(active>=0&&!observing||checking||paused||reading||pending)return;
        if(Input.GetKeyDown(KeyCode.F4)){
            steady=!steady;
            PlayerPrefs.SetInt("muc.steady",steady?1:0);
            Say(steady?"Đã tắt nhịp bước của camera.":"Đã bật nhịp bước của camera.");
        }
        Zoom(Input.GetMouseButton(1));
        float ratio=eye.fieldOfView/64;
        yaw+=Input.GetAxisRaw("Mouse X")*2.2f*ratio;
        pitch=Mathf.Clamp(pitch-Input.GetAxisRaw("Mouse Y")*2.1f*ratio,-78,86);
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
        float sway=steady||moved<.0001f?0:Mathf.Sin(bob)*.011f*ratio;
        p.y=EaseView(p.y,(Input.GetKey(KeyCode.C)?.78f:female?1.49f:1.59f)+sway,Time.deltaTime);
        transform.position=p;
        if(followCatUntil>Time.time && cat && !Roaming){ var d=cat.position-transform.position; d.y=0; if(d.sqrMagnitude>.01f){ transform.rotation=Quaternion.Slerp(transform.rotation,Quaternion.LookRotation(d),Time.deltaTime*1.4f); } }
        focus=FindFocus();
        if(Input.GetKeyDown(KeyCode.R))RequestAction(5);
        else if(!outside&&Input.GetKeyDown(KeyCode.V))RequestAction(LetChoose);
        else if(outside&&AtShop(p)&&(Input.GetKeyDown(KeyCode.Alpha1)||Input.GetKeyDown(KeyCode.Alpha2))){
            int id=Input.GetKeyDown(KeyCode.Alpha1)?26:27;
            if(StreetAvailable(id))RequestAction(id);
            else Say((id==26?items.ball:items.mat)?"Đã có trong túi.":"Hôm nay không đủ tiền.");
        }
        else if(!outside&&Input.GetKeyDown(KeyCode.G))RequestAction(Toss);
        else if(!outside&&Input.GetKeyDown(KeyCode.F)){RequestAction(Recall);OnboardingAction(Recall);followCatUntil=Time.time+1.1f;}
        else if(focus==0&&AwakeCat&&Input.GetKeyDown(KeyCode.B))RequestAction(17);
        else if(focus==0&&AwakeCat&&Input.GetKeyDown(KeyCode.T))RequestAction(18);
        else if(Input.GetKeyDown(KeyCode.Q)&&focus==0&&AwakeCat)RequestAction(11);
        else if(Input.GetKeyDown(KeyCode.Q)&&focus==6)RequestAction(20);
        else if((Input.GetKeyDown(KeyCode.E)||Input.GetMouseButtonDown(0))&&focus!=-1){var id=focus==6&&!morning?20:focus;RequestAction(id);OnboardingAction(id);followCatUntil=Time.time+1.1f;}
    }
    void AnimateFace(float t,SkinnedMeshRenderer skin,int lids,int ears){
        float slow=state==CatState.Sleep&&!Roaming?1:Mathf.Clamp01(1-Mathf.Abs(Mathf.Repeat(t,5.17f)-3.8f)/.19f);
        skin.SetBlendShapeWeight(lids,Mathf.Max(slow,pet*.92f)*100);
        skin.SetBlendShapeWeight(ears,Mathf.Max(pet*.54f,Mathf.Max(0,1-Mathf.Abs(Mathf.Repeat(t,7.3f)-2.2f)*5))*83);
    }
    void AnimateSeated(float t){
        Vector3 gaze=cat.InverseTransformPoint(transform.position);
        float angle=Mathf.Clamp(Mathf.Atan2(gaze.x,gaze.z)*Mathf.Rad2Deg,-43,43);
        float listen=Mathf.Pow(Mathf.Max(0,Mathf.Cos(t*.64f)),12);
        seatedTail.SetBlendShapeWeight(curlKey,Mathf.Clamp01(.32f+.25f*Mathf.Sin(t*1.45f)+.41f*pet+.21f*listen)*100);
        AnimateFace(t,face,blink,ear);
        head.localRotation=Quaternion.Slerp(head.localRotation,Quaternion.Euler(5+pet*9+Mathf.Sin(t*1.6f)*2,angle*(1-pet),Mathf.Sin(t*.97f)*3-pet*8+listen*11)*restHead,Time.deltaTime*5);
        tail.localRotation=Quaternion.AngleAxis(Mathf.Sin(t*(active==0?3:1.2f))*9,Vector3.up)*restTail;
        cat.localScale=new Vector3(1,1+.006f*Mathf.Sin(t*3),1);
    }
    IEnumerator Daily(int i){
        var eye=ActionEye;var transform=eye.transform;float startFov=eye.fieldOfView;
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
            eye.fieldOfView=Mathf.Lerp(startFov,watch?36:i==8?46:53,view);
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
            transform.SetPositionAndRotation(pos,rot);eye.fieldOfView=startFov;active=-1;
            Say("Mực khẽ rừ rừ. Để cậu ấy ngủ thêm chút nữa.");yield break;
        }
        if(i==7){cup.SetPositionAndRotation(startCup,cupRot);drink.SetPositionAndRotation(startCup,cupRot);Play("Bowl",.18f);}
        if(i==9){restSticks.SetActive(true);rice.gameObject.SetActive(false);}
        if(i==8)foreach(var g in grains){g.gameObject.SetActive(false);g.localScale=new(.016f,.011f,.014f);}
        feeding=0;eye.fieldOfView=startFov;palm.gameObject.SetActive(false);chopsticks.gameObject.SetActive(false);
        if(i==8&&!morning)worldFlags|=1<<6;
        transform.SetPositionAndRotation(pos,rot);worldFlags|=1<<i;Refresh();active=-1;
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
        var eye=ActionEye;var transform=eye.transform;float startFov=eye.fieldOfView;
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
            eye.fieldOfView=Mathf.Lerp(startFov,47,view);
            hand.gameObject.SetActive(!observing&&reach>.005f);
            var wrist=front*Quaternion.Euler(-32,-34,166);
            var pad=cat.position+front*new Vector3(.095f,.145f,-.239f);
            hand.SetPositionAndRotation(pad+front*new Vector3(.22f,-.19f,-.23f)*(1-reach)-wrist*new Vector3(-.009f,-.032f,.173f),wrist*restHand);
            if(!hit&&reach>.98f){Play("Mrrp",.42f);hit=true;}
            yield return null;
        }
        transform.SetPositionAndRotation(start,rot);eye.fieldOfView=startFov;
        hand.gameObject.SetActive(false);seatedBody.SetBlendShapeWeight(pawKey,0);active=-1;
        Say("Giỏi lắm, Mực!");
    }
    IEnumerator Interact(int i){
        careCue=carePressed=careHit=false;
        tapSent=0;
        var intent=Purpose(i,AwakeCat);
        if(i==5&&hunting)EndHunt(false);
        yield return AnimateAction(i);
        if(!Guest){
            if(i==1)rhythm.Offer(items);
            else if(intent.HasValue)rhythm.TrySpend(intent.Value);
            if(i==2){rhythm.water=true;rhythm.elapsed+=4;}
            if(i==3){rhythm.clean=true;rhythm.elapsed+=6;}
        }
        if(intent.HasValue||i==5)chosen=null;
        ActionCompleted?.Invoke(i);
        if(intent.HasValue||i is 2 or 3)Refresh();
        if((!checking||exerciseCat)&&!Guest&&AwakeCat&&(i==1||i==2&&!rhythm.bowl))
            CatTrip(i,new(-1.45f,FloorY,targets[i].z));
        careCue=false;tapSent=0;
        SaveDay();
    }
    IEnumerator AnimateAction(int i){
        var eye=ActionEye;var transform=eye.transform;float startFov=eye.fieldOfView;
        if(i>=20||i==6&&!morning){yield return Outing(i==6?20:i);yield break;}
        if(i is >=12 and <=16){yield return UseRoom(i);yield break;}
        active=i;focus=-1;noticeUntil=0;
        if(AwakeCat&&i is 0 or 11 or 17 or 18){
            state=i==18?CatState.Play:CatState.Rest;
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
        if(i is 17 or 18){yield return CatGame(i);yield break;}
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
        Quaternion pose=skip?rot:Quaternion.LookRotation((i==4?new Vector3(2.2f,.974f,1.57f):i==0?cat.position+Vector3.up*.323f:at)-close);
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
            if(task is 0 or 1 or 2 or 3)CareBeat(task,u);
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
                eye.fieldOfView=Mathf.Lerp(startFov,lens,reach);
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
        if(remote){morning=false;if(!Guest)needs.Care(6);Play("Hello");}
        else if(i==4||plant)worldFlags|=1<<task;
        if(remote||i==6)rhythm.elapsed=0;
        if(remote||i==5||i==6)outingMinutes=0;
        if(i==5){
            if(!Guest)rhythm=rhythm.Overnight(needs,morning);
            outside=false;street.SetActive(false);
            morning=true;worldFlags=0;day++;from=new(-.43f,1.46f,1.38f);yaw=174;pitch=12;
        }
        if(i==6){morning=false;from=new(0,1.54f,-2.15f);yaw=0;pitch=24;Play("Street",.12f);Play("Hello");}
        if(remote||i is 5 or 6){morningAwake=jumping=false;wakeClock=0;ResetCatLife();}
        pet=0;eye.fieldOfView=startFov;focusLens.farFocusStart.value=7;focusLens.farFocusEnd.value=220;
        palm.gameObject.SetActive(false);left.gameObject.SetActive(false);tools.gameObject.SetActive(false);report.SetActive(false);transform.position=from;
        transform.rotation=skip?Quaternion.Euler(pitch,yaw,0):rot;
        Refresh();
        if(skip)for(float u=0;u<1;u+=Time.deltaTime/.65f){fade=Mathf.SmoothStep(1,0,u);yield return null;}
        fade=0;active=-1;
        Say(plant?"Đất đã đủ ẩm. Nắng vừa tới bậu cửa.":remote?"Tan ca tại nhà. Mực đã dậy.":i switch{5=>MorningNote(),6=>"Tan ca. Mực nghe tiếng mở cửa.",4=>"Bản thử đã chạy. Mực trong game cũng biết lim dim rồi.",0=>"Mực rúc đầu vào lòng bàn tay.",1=>"Đã đổ hạt vào bát.",2=>"Nước sạch cho Mực.",_=>"Khay cát đã sạch."});
    }
    System.Action film;
    void LateUpdate(){
        TickRoomProbe();
        CoatDistance();
        TickFingers();
        if(!hide)TickCareEffects();
        float level=musicLevel*(active is 0 or 11 or 17 or 18?.48f:outside?.67f:1);
        music.volume=Mathf.MoveTowards(music.volume,level,Time.unscaledDeltaTime*.54f);
        if(!checking||!eye.targetTexture||active<0&&!exerciseCat)return;
        eye.Render();film?.Invoke();
    }
}
