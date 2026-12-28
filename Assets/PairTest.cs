using System;
using System.Collections;
using System.IO;
using UnityEngine;

public partial class Home
{
    IEnumerator CheckPair(){
        bool host=Array.IndexOf(Environment.GetCommandLineArgs(),"-hostTest")>=0;
        string dir="Art/QA/Coop/";
        Directory.CreateDirectory(dir);
        ChooseCharacter(!host);
        Debug.Assert(female==!host&&linhJournal&&faces&&anAvatar&&linhAvatar);
        string name=PlayerName;
        var rt=new RenderTexture(1280,720,24);
        eye.targetTexture=rt;
        var img=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
        void Capture(string suffix){
            eye.Render();RenderTexture.active=rt;
            img.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            File.WriteAllBytes(dir+name+suffix+".png",img.EncodeToPNG());
            RenderTexture.active=null;
        }
        void Aim(Vector3 position,Vector3 point){
            transform.position=position;transform.LookAt(point);
            yaw=transform.eulerAngles.y;pitch=Mathf.DeltaAngle(0,transform.eulerAngles.x);
        }
        IEnumerator WaitFor(Func<bool> pass,string step){
            float end=Time.realtimeSinceStartup+42;
            while(!pass()){
                if(Time.realtimeSinceStartup>end||link==null){
                    Debug.LogError($"PAIR failed {step} {status} active={active} pending={pending} flags={worldFlags}");
                    Application.Quit(21);yield break;
                }
                yield return null;
            }
            Debug.Log("PAIR "+name+" "+step);
        }
        address="127.0.0.1";
        StartRoom(host,Environment.GetEnvironmentVariable("MUC_TEST_CODE"),28741);
        if(host)Debug.Log("PAIR listening "+System.Diagnostics.Process.GetCurrentProcess().Id);
        yield return WaitFor(()=>paired&&companion&&partner.female!=female,"connected");
        var start=new Vector3(host?-.97f:.97f,host?1.59f:1.49f,-1.74f);
        Aim(start,new Vector3(-start.x,1.23f,start.z));
        for(int k=0;k<19;k++){eye.Render();yield return null;}
        yield return WaitFor(()=>Mathf.Abs(partner.p.x+start.x)<.06f,"pose");
        for(int k=0;k<18;k++){eye.Render();yield return null;}
        Capture("Peer");
        // Two distinct guest positions acknowledge the sleeping and landed snapshots.
        // The host must not advance the clock before the guest has seen each state.
        var bed=new Vector3(-1.44f,.58f,1.49f);
        if(host){
            morning=true;morningAwake=false;wakeClock=0;
            ResetCatLife();Refresh();
            Aim(start,bed);
        }
        yield return WaitFor(()=>morning&&!AwakeCat&&nap.gameObject.activeSelf,"asleep");
        if(!host)Aim(start+Vector3.forward*.24f,bed);
        else yield return WaitFor(()=>Mathf.Abs(partner.p.z-start.z-.24f)<.02f,"guest saw bed");
        exerciseCat=true;
        if(host)wakeClock=rules.wakeSeconds;
        yield return WaitFor(()=>AwakeCat&&jumping&&Roaming&&!nap.gameObject.activeSelf,"awake");
        yield return WaitFor(()=>jumping&&(host?hop>1.12f:partner.leap>0),"airborne");
        yield return WaitFor(()=>morning&&AwakeCat&&!jumping&&cat.position.y<=FloorY+.001f,"landed");
        if(!host)Aim(start,cat.position);
        else{
            yield return WaitFor(()=>Mathf.Abs(partner.p.z-start.z)<.02f,"guest saw landing");
            morning=morningAwake=false;wakeClock=0;
            ResetCatLife();Refresh();
        }
        yield return WaitFor(()=>!morning&&AwakeCat&&!Roaming&&!jumping,"evening restored");
        if(!host)RequestAction(Recall);
        yield return WaitFor(()=>!pending&&!Roaming&&cat.position.z<-.7f,"recall");
        exerciseCat=false;
        foreach(int id in new[]{17,18}){
            if(host==(id==18)){
                yield return new WaitForSecondsRealtime(.6f);
                Aim(cat.position+new Vector3(0,1.1f,.84f),targets[0]);
                RequestAction(id);
            }
            yield return WaitFor(()=>active==id,"care "+id);
            if(!host&&id==17){
                yield return WaitFor(()=>careCue&&handPhase>=CareCenter(17)-.035f,"bath cue");
                PressCare();PressCare();
            }
            yield return WaitFor(()=>!performing&&active<0,"finished "+id);
        }
        yield return WaitFor(()=>needs.bond>=7,"shared care");
        if(host){
            Aim(new(-.89f,1.09f,-2.12f),new(.87f,.82f,-1.48f));
            for(int k=0;k<6;k++){eye.Render();yield return null;}
            Capture("Together");
            Aim(new(-.19f,1.08f,-2.09f),new(-1.21f,.6f,-.71f));
        }
        if(!host){
            yield return new WaitForSecondsRealtime(1);
            Aim(new(-.98f,1.49f,-.71f),targets[1]);RequestAction(1);
        }
        yield return WaitFor(()=>active==1,"food");
        if(!host)SendPair(Pose(1,2));
        yield return new WaitForSeconds(2.05f);
        Capture("Feed");
        yield return WaitFor(()=>!performing&&rhythm.bowl&&!rhythm.water,"shared meal");
        if(host){
            yield return new WaitForSeconds(.8f);
            Aim(new(-.94f,1.55f,-1.01f),targets[2]);RequestAction(2);
        }
        yield return WaitFor(()=>!performing&&rhythm.water&&rhythm.bowl,"water");
        if(!host){
            yield return new WaitForSeconds(.7f);
            Aim(new(.59f,1.49f,-2.12f),targets[12]);RequestAction(12);
        }
        yield return WaitFor(()=>!performing&&!lamps[0].enabled,"lamp");
        if(host){
            yield return new WaitForSeconds(.7f);
            Aim(new(0,1.54f,-2.02f),targets[6]);RequestAction(20);
        }
        yield return WaitFor(()=>!performing&&outside,"street");
        if(!host){
            yield return new WaitForSeconds(.65f);
            Aim(streetOrigin+new Vector3(-2.1f,1.49f,2.9f),streetOrigin+stops[2]);RequestAction(23);
        }
        yield return WaitFor(()=>!performing&&Budget==68000&&HasOrange,"orange 68000");
        if(host){
            yield return new WaitForSeconds(.75f);
            Aim(streetOrigin+new Vector3(0,1.54f,-2.85f),streetOrigin+stops[0]);RequestAction(21);
        }
        yield return WaitFor(()=>!performing&&!outside&&Budget==68000&&rhythm.bowl&&rhythm.water&&!lamps[0].enabled,"home");
        if(!host){
            yield return new WaitForSecondsRealtime(.9f);
            Aim(new(-.55f,1.49f,2.04f),targets[13]);RequestAction(13);
        }
        yield return WaitFor(()=>active==13,"disconnect during action");
        if(host)yield return WaitFor(()=>!paired&&!companion,"peer left");
        else LeaveRoom("");
        StartCoroutine(Finish());
        IEnumerator Finish(){
            yield return new WaitForSecondsRealtime(3);
            if(lamps[1].enabled==host){Debug.LogError("PAIR failed guest rollback");Application.Quit(22);yield break;}
            eye.targetTexture=null;rt.Release();
            Debug.Log("PAIR passed "+name);
            Application.Quit(0);
        }
    }
}
