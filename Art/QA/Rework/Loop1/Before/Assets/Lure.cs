using UnityEngine;

public partial class Home
{
    Transform lure;

    void ShowLure(bool show,Vector3 floorPoint){
        if(!show){
            if(lure)lure.gameObject.SetActive(false);
            return;
        }
        if(!lure){
            lure=new GameObject("Mực · Chuột vải").transform;
            lure.gameObject.SetActive(false);
            // Dimensions in millimetres, with the floor at local Y = 0.
            void Part(string label,Vector3 size,Vector3 center,Color color,float yaw=0,float tilt=0){
                var piece=CareProp(label,PrimitiveType.Sphere,size*.001f,color);
                piece.SetParent(lure,false);
                piece.SetLocalPositionAndRotation(center*.001f,Quaternion.Euler(tilt,yaw,0));
                piece.gameObject.SetActive(true);
            }
            Color mango=new(1,.48f,.035f),cream=new(1,.84f,.48f),coral=new(.93f,.145f,.065f),button=new(.028f,.012f,.019f);
            Part("Body",new(77,62,101),new(0,31,-9),mango);
            Part("Snout",new(51,40,52),new(0,24,32),cream);
            Part("Nose",new(15,13,15),new(0,30,56),button);
            for(int s=-1;s<=1;s+=2){
                Part("Ear",new(36,35,15),new(s*26,53,12),coral,s*24,-36);
                Part("Inner ear",new(24,23,7),new(s*28,57,17),cream,s*24,-36);
                Part("Eye",Vector3.one*12,new(s*16,43,31),button);
            }
            for(int i=0;i<4;i++){
                float z=-12-9*i;
                float y=31+31*Mathf.Sqrt(1-Mathf.Pow((z+9)/50.5f,2));
                Part("Stitch",new(10,3,3),new(0,y,z),cream,18);
            }
            Part("Cord",new(8,8,39),new(-6,12,-65),coral,18,-26);
            Part("Cord",new(8,8,30),new(-7,5,-91),coral,-24);
            Part("Knot",Vector3.one*13,new(0,6.5f,-103),coral);
            Debug.Assert(lure.childCount==16);
        }
        lure.position=floorPoint;
        lure.gameObject.SetActive(true);
    }
}
