using UnityEngine;
using UnityEngine.Rendering.HighDefinition;
using System.Collections;
using System.Linq;
using System.IO;

public partial class Home : MonoBehaviour
{
    // Camera.Render does not include IMGUI. Capture the completed player frame.
    IEnumerator CheckHud(){
        Application.runInBackground=true;
        string dir=Directory.CreateDirectory("Art/QA/Hud").FullName;
        foreach(string view in new[]{"Menu","Care","Zoom","Bag","Journal","Timing","Hunt","Shop"}){
            paused=view=="Menu";reading=view is "Bag" or "Journal";journalOpen=view=="Journal";help=true;
            focus=-1;
            if(view=="Hunt"){
                exerciseCat=true;
                transform.position=new(0,.83f,-1.48f);
                for(int i=0;i<3;i++){
                    var target=new Vector3(i==1?-.68f:.69f,FloorY,-.45f);
                    transform.LookAt(target);
                    if(!TossMouse(transform.position,transform.forward)||TossMouse(transform.position,transform.forward)){
                        Debug.LogError("Lure selection failed");Application.Quit(29);yield break;
                    }
                    if(i==0){
                        yield return new WaitForSeconds(.52f);
                        yield return new WaitForEndOfFrame();
                        var mouse=ScreenCapture.CaptureScreenshotAsTexture();
                        File.WriteAllBytes(Path.Combine(dir,view+".png"),mouse.EncodeToPNG());
                        Debug.Log($"MUC HUD {view} {mouse.width}x{mouse.height}");
                        Destroy(mouse);
                    }
                    float limit=Time.time+10;
                    while(hunting&&Time.time<limit)yield return null;
                    if(hunting||lure.gameObject.activeSelf||catches!=(i+1)%3){Debug.LogError("Hunt failed "+i);Application.Quit(30);yield break;}
                }
                if(needs.bond!=6){Debug.LogError("Hunt reward failed");Application.Quit(31);yield break;}
                exerciseCat=false;
                Debug.Log("MUC hunt caught=3 bond=6");
                continue;
            }
            if(view=="Timing"){
                var wash=StartCoroutine(Interact(17));
                while(!careCue||handPhase<.28f)yield return null;
                yield return new WaitForEndOfFrame();
                var timing=ScreenCapture.CaptureScreenshotAsTexture();
                File.WriteAllBytes(Path.Combine(dir,view+".png"),timing.EncodeToPNG());
                Debug.Log($"MUC HUD {view} {timing.width}x{timing.height}");
                Destroy(timing);
                while(handPhase<CareCenter(17))yield return null;
                PressCare();PressCare();
                yield return wash;
                if(!careHit||needs.bond!=3){Debug.LogError("Timing reward failed");Application.Quit(28);yield break;}
                continue;
            }
            if(view=="Zoom"){
                for(float t=0;t<.65f;t+=Time.deltaTime){Zoom(true);yield return null;}
                if(eye.fieldOfView>38.1f){Debug.LogError("Zoom failed");Application.Quit(27);yield break;}
            }else eye.fieldOfView=64;
            if(view=="Care"){
                transform.position=new Vector3(.08f,1.21f,-1.12f);
                transform.LookAt(targets[0]);
                focus=FindFocus();
                if(focus!=0){Debug.LogError("HUD care focus failed");Application.Quit(26);yield break;}
            }
            if(view=="Shop"){
                outside=true;street.SetActive(true);Refresh();
                transform.position=streetOrigin+new Vector3(-5.8f,1.54f,2.9f);
                transform.LookAt(streetOrigin+stops[1]);focus=FindFocus();
                Say("Tầng 1 · Quầy hàng bên trái, hồ koi bên phải.");
            }
            for(int i=0;i<15;i++)yield return null;
            yield return new WaitForEndOfFrame();
            var image=ScreenCapture.CaptureScreenshotAsTexture();
            File.WriteAllBytes(Path.Combine(dir,view+".png"),image.EncodeToPNG());
            Debug.Log($"MUC HUD {view} {image.width}x{image.height}");
            Destroy(image);
        }
        Application.Quit();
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
        morning=everyday;worldFlags=0;rhythm=DayRhythm.FromLegacy((1<<start)-1);Refresh();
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
            if(round==15){
                needs.hygiene=31;needs.mood=40;needs.energy=75;
                foreach(int id in new[]{17,18}){
                    var play=StartCoroutine(Interact(id));
                    yield return new WaitForSeconds(1.95f);
                    int row=id==17?1:2;
                    bool Visible(int index)=>careEffects[row,index]&&careEffects[row,index].gameObject.activeInHierarchy;
                    if(active!=id||effectRow!=row||!Enumerable.Range(0,3).Any(Visible)){
                        Debug.LogError("Care effect missing "+id);Application.Quit(19);yield break;
                    }
                    Capture(id==17?"Bath":"Ball");yield return play;
                    if(active!=-1||hand.gameObject.activeSelf||grip.gameObject.activeSelf)throw new System.InvalidOperationException("Care cleanup");
                    yield return null;
                    if(effectRow!=-1||Enumerable.Range(0,3).Any(Visible)||(id==17?careTowel:careBall).gameObject.activeSelf
                        ||needs.hygiene!=73||needs.mood!=(id==17?45:69)||needs.energy!=(id==17?75:63)){
                        Debug.LogError("Care results failed "+id);Application.Quit(20);yield break;
                    }
                    Debug.Log($"MUC care effect={row} action={id} cleanup=True");
                }
                Debug.Log("MUC care bath+ball");
            }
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
            bool watch=!AwakeCat&&i==0;
            Intent? intent=i switch{0=>watch?Intent.Rest:Intent.Comfort,1=>Intent.Eat,_=>null};
            int cost=intent.HasValue?DayRhythm.Cost(intent.Value):i switch{2=>4,3=>6,_=>0};
            int elapsed=remote||i is 5 or 6?0:rhythm.elapsed+cost;
            int[] uses=i==5?new int[rhythm.uses.Length]:(int[])rhythm.uses.Clone();
            if(intent.HasValue)uses[(int)intent.Value]++;
            var expected=remote||i==6?1080:i==5?420:Mathf.Min(1439,minutes+cost+(i switch{4=>150,7=>15,8 or 10=>5,9=>35,_=>0}));
            int flags=worldFlags;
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
            Debug.Log($"MUC committed={i} day={day} morning={morning} flags={worldFlags} clock={minutes}");
            bool valid=i switch{
                0=>worldFlags==flags&&(!watch||morning),
                1=>worldFlags==flags&&rhythm.bowl,
                2=>worldFlags==flags&&rhythm.water,
                3=>worldFlags==flags&&rhythm.clean,
                5=>morning&&worldFlags==0&&!rhythm.bowl&&!rhythm.water&&!rhythm.clean&&!rhythm.ate,
                4 or 6 when remote||i==6=>!morning&&Available(4)&&worldFlags==flags,
                8 when !morning=>worldFlags==(flags|1<<8|1<<6),
                _=>worldFlags==(flags|1<<i)
            };
            if(!valid||!rhythm.Valid||rhythm.elapsed!=elapsed||!rhythm.uses.SequenceEqual(uses)||
                minutes!=expected||nap.gameObject.activeInHierarchy==AwakeCat||cat.gameObject.activeInHierarchy!=AwakeCat){
                Debug.LogError($"State failed {i}, expected clock={expected}");Application.Quit(4);yield break;
            }
            if(round>=14&&everyday&&i==6)yield return Greet();
            if(round>=14&&everyday&&day==2&&i==1){
                transform.position=new(-1.35f,.4f,-1.58f);
                exerciseCat=true;Wander();
                for(int k=0;k<900&&visitTime<1;k++)yield return null;
                if(visit!=1||bend<.8f){Debug.LogError("Food first failed");Application.Quit(16);yield break;}
            }
            if(round>=12&&i==2&&!morning&&rhythm.bowl){
                transform.position=new(-1.35f,.4f,-1.58f);
                transform.LookAt(new Vector3(-1.63f,.19f,-.71f));
                exerciseCat=true;
                lastVisit=0;visit=0;Wander();
                for(int k=0;k<900&&visitTime<1.07f;k++)yield return null;
                if(visit!=1||bend<.8f){Debug.LogError("Mực chưa tới bát "+cat.position);Application.Quit(11);yield break;}
                for(int k=0;k<8;k++){eye.Render();yield return null;}
                Capture("Eat");Debug.Log($"MUC eat {cat.position} head={walkHead.position}");
                for(int k=0;k<900&&Roaming;k++)yield return null;
                if(Roaming||rhythm.bowl||!rhythm.ate){Debug.LogError("Meal not consumed");Application.Quit(11);yield break;}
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
            wakeClock=rules.wakeSeconds;exerciseCat=true;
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
            // A random rest spot can produce a short but valid route. Require clear movement,
            // while avoiding a flaky arbitrary one-metre threshold in a 24-second sample.
            if(distance<.35f||!AwakeCat||nap.gameObject.activeInHierarchy){Debug.LogError("Wander failed");Application.Quit(18);yield break;}
            if(day!=3||items.salmon!=1||items.ball||items.mat||Budget!=100000||items.stamps!=1||items.errands!=0){
                Debug.LogError("Inventory after two days failed");Application.Quit(21);yield break;
            }
            yield return Interact(20);
            transform.position=streetOrigin+new Vector3(-5.8f,1.54f,2.9f);
            Debug.Log($"MUC daily stamps={items.stamps} errands={items.errands}");
            foreach(int id in new[]{26,27}){
                if(!AtShop(transform.position)||!StreetAvailable(id)){
                    Debug.LogError("Shop unavailable "+id);Application.Quit(22);yield break;
                }
                yield return Interact(id);
                int balance=Budget;
                if(balance!=(id==26?76000:24000)||!(id==26?items.ball:items.mat)||StreetAvailable(id)){
                    Debug.LogError("Purchase failed "+id);Application.Quit(23);yield break;
                }
                yield return Outing(id);
                if(items.Buy(rules,id)||Budget!=balance){
                    Debug.LogError("Duplicate purchase "+id);Application.Quit(24);yield break;
                }
            }
            yield return Interact(21);
            if(outside||!items.ball||!items.mat||Budget!=24000||items.salmon!=1||!cushion||!cushion.gameObject.activeInHierarchy){
                Debug.LogError("Inventory return failed");Application.Quit(25);yield break;
            }
            Debug.Log($"MUC purchases 26+27 duplicates=False VND={Budget} salmon={items.salmon} cushion=True");
        }
        bool pass=(everyday?morning&&day==(round<7?2:3)&&worldFlags==0:end==7?day==2&&!morning:
            end==1?rhythm.uses[(int)Intent.Comfort]>0:rhythm.water&&rhythm.clean&&(rhythm.bowl||rhythm.ate))
            &&sounds.Length==18&&fish.Length==11&&fans.Length==7;
        film=null;shot=null;eye.targetTexture=null;rt.Release();
        Debug.Log("MUC routine "+pass);Application.Quit(pass?0:3);
    }
}
