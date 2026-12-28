using UnityEngine;
using System.Collections.Generic;

public partial class Home
{
    const int FoodCount=480, FoodSides=8, FoodStride=4*FoodSides;
    Mesh foodMesh;
    Transform scoopLoad;
    Vector3 loadScale, loadPosition;
    readonly Vector3[] foodVertices=new Vector3[FoodCount*FoodStride];
    readonly Vector3[] foodNormals=new Vector3[FoodCount*FoodStride];
    readonly Vector3[] biscuit=new Vector3[FoodStride], biscuitNormals=new Vector3[FoodStride];
    readonly Vector3[] landing=new Vector3[FoodCount], launch=new Vector3[FoodCount];
    readonly Quaternion[] resting=new Quaternion[FoodCount];

    void InitFood(){
        for(int i=0;i<3;i++)care.Find("Meal"+i).gameObject.SetActive(false);
        scoopLoad=tools.Find("Scoop/Kibble");
        loadScale=scoopLoad.localScale;
        loadPosition=scoopLoad.localPosition;
        var materials=scoopLoad.GetComponent<Renderer>().sharedMaterials;
        var batch=new GameObject("Pouring biscuits");
        batch.transform.SetParent(care,true);
        var renderer=batch.AddComponent<MeshRenderer>();
        renderer.sharedMaterials=materials;
        var tint=new MaterialPropertyBlock();
        for(int i=0;i<materials.Length;i++){
            tint.SetColor("_BaseColor",materials[i].GetColor("_BaseColor")*new Color(.81f,1.08f,1.12f));
            renderer.SetPropertyBlock(tint,i);
            scoopLoad.GetComponent<Renderer>().SetPropertyBlock(tint,i);
        }
        foodMesh=new Mesh{name="Kibble pile"};
        foodMesh.MarkDynamic();
        batch.AddComponent<MeshFilter>().sharedMesh=foodMesh;
        var faces=new List<int>[materials.Length];
        for(int i=0;i<faces.Length;i++)faces[i]=new List<int>();
        for(int j=0;j<FoodStride;j++){
            int ring=j/FoodSides;
            float a=j%FoodSides*Mathf.PI*2/FoodSides;
            float x=Mathf.Cos(a),z=Mathf.Sin(a);
            bool cap=ring==0||ring==3;
            float r=(cap?.75f:1)*(1+.073f*Mathf.Sin(3*a));
            float sign=ring<2?-1:1;
            biscuit[j]=new(.0068f*r*x,sign*(cap?.0036f:.0022f),.0061f*r*z);
            biscuitNormals[j]=new Vector3(x,sign*(cap?5:.38f),z).normalized;
        }
        var random=new System.Random(477);
        float Jitter()=>(float)random.NextDouble()*2-1;
        for(int i=0;i<FoodCount;i++){
            int layer=i/120;
            int slot=i%120*47%120;
            float a=slot*2.399963f+layer*1.43f;
            float r=Mathf.Sqrt((slot+.5f)/120);
            float radius=r*(.077f+.002f*layer);
            float height=.0856f+layer*(.008f+.0045f*(1-r*r))+.0007f*Jitter();
            landing[i]=new(-1.8f+radius*Mathf.Cos(a),height,-.71f+radius*Mathf.Sin(a));
            resting[i]=Quaternion.Euler(24*Jitter(),180*Jitter(),24*Jitter());
            int k=i*FoodStride;
            var f=faces[random.Next(faces.Length)];
            for(int j=0;j<FoodSides;j++){
                int next=(j+1)%FoodSides;
                for(int ring=0;ring<3;ring++){
                    int p=k+ring*FoodSides+j,q=k+ring*FoodSides+next;
                    f.Add(p);f.Add(p+FoodSides);f.Add(q);
                    f.Add(q);f.Add(p+FoodSides);f.Add(q+FoodSides);
                }
                if(j==0||next==0)continue;
                f.Add(k);f.Add(k+j);f.Add(k+next);
                int top=k+3*FoodSides;
                f.Add(top);f.Add(top+next);f.Add(top+j);
            }
        }
        foodMesh.vertices=foodVertices;
        foodMesh.subMeshCount=faces.Length;
        for(int i=0;i<faces.Length;i++)foodMesh.SetTriangles(faces[i],i,false);
        Debug.Assert(foodMesh.vertexCount==FoodCount*FoodStride && landing[FoodCount-1].y<.154f);
    }

    void ResetFood(bool full){
        scoopLoad.localScale=loadScale;
        scoopLoad.localPosition=loadPosition;
        System.Array.Clear(launch,0,FoodCount);
        if(full)PourFood(Vector3.zero,Quaternion.identity,1);
        else { System.Array.Clear(foodVertices,0,foodVertices.Length); foodMesh.vertices=foodVertices; }
    }

    void PourFood(Vector3 mouth,Quaternion toolRot,float u){
        float drained=Mathf.Clamp01((u-.34f)/.35f);
        float scale=Mathf.Sqrt(1-drained);
        // Home applies the new tool pose after this call. Offset in tool space.
        Vector3 offset=new(0,-.009f*(1-scale)+.014f*drained,.131f*(1-scale));
        scoopLoad.localScale=loadScale*scale;
        scoopLoad.localPosition=loadPosition+scoopLoad.parent.InverseTransformVector(
            tools.TransformDirection(new Vector3(0,offset.y,-offset.z)));
        for(int i=0;i<FoodCount;i++){
            float t=(u-.34f-.35f*i/FoodCount)*4.3f;
            if(t<-.076f)break;
            float lane=.019f*Mathf.Sin(i*7.3f);
            var lip=mouth+toolRot*new Vector3(lane,.004f,-lane*lane*16);
            if(t<0){
                float slide=1+t/.076f;
                var start=mouth+toolRot*new Vector3(lane,-.016f,-.034f);
                PlaceBiscuit(i,Vector3.Lerp(start,lip,slide*slide),toolRot*resting[i],Mathf.Clamp01(slide*3));
                continue;
            }
            if(launch[i]==Vector3.zero)
                launch[i]=lip;
            var end=landing[i];
            var pos=end;
            var rot=resting[i];
            float fall=Mathf.Sqrt(2*Mathf.Max(.01f,launch[i].y-end.y)/9.81f);
            float bounce=(t-fall)/.156f;
            if(bounce<1){
                float f=Mathf.Clamp01(t/fall);
                float b=Mathf.Clamp01(bounce);
                var impact=Vector3.Lerp(new Vector3(-1.8f,end.y,-.71f),end,.77f);
                pos=Vector3.Lerp(launch[i],impact,f)+Vector3.up*((launch[i].y-end.y)*f*(1-f));
                pos+= (end-impact)*(b*(2-b))+Vector3.up*(.011f+(.004f*Mathf.Cos(i)))*4*b*(1-b);
                rot*=Quaternion.Euler((1-f)*(245+i%7*40)+85*(1-b),0,(1-b)*(i%91));

            }
            PlaceBiscuit(i,pos,rot,1);
        }
        foodMesh.vertices=foodVertices;
        foodMesh.normals=foodNormals;
        foodMesh.RecalculateBounds();
    }

    void PlaceBiscuit(int i,Vector3 pos,Quaternion rot,float size){
        for(int j=0;j<FoodStride;j++){
            int k=i*FoodStride+j;
            foodVertices[k]=pos+(rot*biscuit[j])*size;
            foodNormals[k]=rot*biscuitNormals[j];
        }
    }
}
