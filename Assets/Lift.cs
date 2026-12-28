using System.Collections;
using UnityEngine;

public partial class Home
{
    public Transform lift;
    bool riding;
    System.Action<string> shot;

    // Called under a black frame. Keep both network avatars anchored to their departure point.
    IEnumerator Ride(bool down){
        riding=true;
        lift.gameObject.SetActive(true);
        HideCompanion();
        var start=lift.position;
        var leftDoor=lift.Find("DoorL");var rightDoor=lift.Find("DoorR");
        var push=lift.Find(down?"Button1":"Button5");
        var button=push.position;
        var l=leftDoor.position;var r=rightDoor.position;
        var far=eye.farClipPlane;
        var intensity=sun.intensity;
        sun.intensity=0;eye.farClipPlane=9;
        float height=female?1.49f:1.59f;
        var panel=start+new Vector3(.52f,height-.14f,.49f);
        int previous=0;
        bool pressed=false,chime=false,sawButton=false,sawHall=false;
        for(float t=0;t<6.85f;t+=Time.deltaTime){
            float shut=Ease(t,1.18f,2.38f)*(1-Ease(t,4.75f,5.97f));
            leftDoor.position=l-Vector3.right*(.62f*(1-shut));
            rightDoor.position=r+Vector3.right*(.62f*(1-shut));
            float travel=Ease(t,2.4f,4.72f);
            int floor=Mathf.RoundToInt(Mathf.Lerp(down?5:1,down?1:5,travel));
            if(previous!=floor){
                for(int k=1;k<=5;k++)lift.Find("Floor"+k).gameObject.SetActive(k==floor);
                lift.Find("Lobby1").gameObject.SetActive(floor==1);
                lift.Find("Lobby5").gameObject.SetActive(floor==5);
                previous=floor;
                if(checking)Debug.Log("MUC lift "+floor);
            }
            float step=Ease(t,.08f,1.05f)*(1-Ease(t,1.85f,2.76f));
            handPhase=Mathf.InverseLerp(.87f,1.99f,t);
            float reach=Ease(t,.87f,1.38f)*(1-Ease(t,1.57f,1.99f));
            float press=Ease(t,1.34f,1.44f)*(1-Ease(t,1.5f,1.62f));
            float exit=Ease(t,5.71f,6.85f);
            var cabin=start+new Vector3(-.07f,height,-.63f+1.48f*exit);
            var pos=Vector3.Lerp(cabin,panel,step);
            pos.y+=.013f*Mathf.Sin(t*9)*(step+exit)+.012f*Mathf.Sin(6.28f*travel)*(down?1:-1);
            var look=start+new Vector3(0,1.46f+.36f*Ease(t,2,3)*(1-Ease(t,4.85f,5.7f)),1.2f+1.95f*exit);
            transform.SetPositionAndRotation(pos,Quaternion.LookRotation(Vector3.Lerp(look,button+Vector3.up*.09f,step)-pos));
            push.position=button+Vector3.forward*(.005f*press);
            hand.gameObject.SetActive(reach>.01f);
            var wrist=Quaternion.Euler(-10,12+7*(1-reach),-12);
            var tip=push.position+new Vector3(.11f,-.31f,-.34f)*(1-reach)-Vector3.forward*.007f;
            hand.SetPositionAndRotation(tip-wrist*new Vector3(-.04f,-.029f,.164f),wrist*restHand);
            if(!pressed&&press>.45f){Play("Switch",.32f);pressed=true;}
            if(!chime&&t>=4.77f){Play("Door",.17f);chime=true;}
            fade=1-Ease(t,0,.34f)+Ease(t,6.41f,6.85f);
            if(shot!=null){
                if(!sawButton&&t>=1.42f){shot(down?"Press1":"Press5");sawButton=true;}
                if(!sawHall&&t>=5.95f){shot(down?"Lobby1":"Lobby5");sawHall=true;}
            }
            yield return null;
        }
        fade=1;hand.gameObject.SetActive(false);
        leftDoor.position=l;rightDoor.position=r;push.position=button;
        lift.gameObject.SetActive(false);riding=false;
        eye.farClipPlane=far;sun.intensity=intensity;
    }
}
