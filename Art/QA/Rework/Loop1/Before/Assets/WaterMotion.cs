using UnityEngine;
using System.Collections.Generic;

public partial class Home
{
    const int JetSteps=36, Sides=16, Drops=10, Latitudes=6, Rings=28, Rim=80;
    readonly Vector3[] jetPoints=new Vector3[(JetSteps+1)*Sides+Drops*(Latitudes+1)*Sides];
    readonly Vector3[] poolPoints=new Vector3[(Rings+1)*Rim];
    readonly Vector3[] circle=new Vector3[Rim];
    Mesh jet,pool;
    GameObject water;
    Material glint;

    static void ConnectRings(List<int> faces,int start,int steps,int sides){
        for(int row=0;row<steps;row++)for(int i=0;i<sides;i++){
            int a=start+row*sides+i,b=start+row*sides+(i+1)%sides;
            faces.Add(a);faces.Add(b);faces.Add(a+sides);
            faces.Add(a+sides);faces.Add(b);faces.Add(b+sides);
        }
    }

    void InitWater(){
        water=care.Find("Water").gameObject;
        water.transform.SetPositionAndRotation(new Vector3(targets[2].x,0,targets[2].z),Quaternion.identity);
        water.transform.localScale=Vector3.one;
        stream.transform.localScale=Vector3.one;
        if(stream.TryGetComponent<Collider>(out var collider))collider.enabled=false;
        for(int i=0;i<Rim;i++){
            float a=2*Mathf.PI*i/Rim;
            circle[i]=new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));
        }
        var faces=new List<int>();
        ConnectRings(faces,0,Rings,Rim);
        pool=new Mesh{name="Bowl water"};
        pool.MarkDynamic();pool.vertices=poolPoints;pool.SetTriangles(faces,0);
        water.GetComponent<MeshFilter>().sharedMesh=pool;
        faces.Clear();
        ConnectRings(faces,0,JetSteps,Sides);
        jet=new Mesh{name="Pour",subMeshCount=2};
        jet.MarkDynamic();jet.vertices=jetPoints;
        // Reflect a narrow strip of window light off the jet and droplets.
        var highlights=new List<int>();
        for(int i=JetSteps-1;i>=0;i--){
            int offset=(i*Sides+1)*6;
            for(int j=0;j<6;j++)highlights.Add(faces[offset+j]);
            faces.RemoveRange(offset,6);
        }
        jet.SetTriangles(faces,0);
        for(int i=0;i<Drops;i++)
            ConnectRings(highlights,(JetSteps+1+i*(Latitudes+1))*Sides,Latitudes,Sides);
        jet.SetTriangles(highlights,1);
        stream.GetComponent<MeshFilter>().sharedMesh=jet;
        var renderer=stream.GetComponent<Renderer>();
        glint=new Material(renderer.sharedMaterial);
        glint.SetColor("_EmissiveColor",new Color(.83f,1.08f,1.15f));
        renderer.sharedMaterials=new[]{renderer.sharedMaterial,glint};
    }

    void OnDestroy(){link?.Dispose();Destroy(roomCube);Destroy(jet);Destroy(pool);Destroy(glint);Destroy(foodMesh);Destroy(jugSurface);}

    Mesh jugSurface;
    readonly Vector3[] liquidPoints=new Vector3[2*41];
    void FillJug(Vector3 mouth,Quaternion turn,float u){
        if(!jugSurface){
            jugSurface=new Mesh{name="Jug meniscus"};jugSurface.MarkDynamic();
            var indices=new List<int>();
            for(int k=0;k<80;k+=2)indices.AddRange(new[]{k,k+2,k+1,k+1,k+2,k+3});
            jugSurface.vertices=liquidPoints;jugSurface.triangles=indices.ToArray();
            liquid.GetComponent<MeshFilter>().sharedMesh=jugSurface;
            liquid.GetComponent<Renderer>().sharedMaterial=water.GetComponent<Renderer>().sharedMaterial;
        }
        liquid.SetActive(u<.71f);
        if(u>=.71f)return;
        // Horizontal slice through the bowl of the jug and its flared pouring lip.
        float slope=-(turn*Vector3.forward).y/(turn*Vector3.up).y;
        float line=Mathf.Min(.015f,.045f-.065f*slope)-.047f*Ease(u,.655f,.71f);
        for(int k=0;k<=40;k++){
            float z=Mathf.Lerp(Mathf.Max(-.037f,(-.045f-line)/Mathf.Max(.03f,slope)),.065f,k/40f);
            float h=line+z*slope;
            float r=.039f-.01f*Ease(-h,.025f,.046f);
            float w=Mathf.Sqrt(Mathf.Max(0,r*r-z*z));
            if(z>.025f&&h>.014f)w=Mathf.Max(w,.01f*(1-Ease(z,.041f,.066f)));
            var center=mouth+turn*new Vector3(0,h-.046f,z-.065f);
            for(int j=0;j<2;j++)liquidPoints[2*k+j]=liquid.transform.InverseTransformPoint(center+turn*Vector3.right*(j==0?-w:w));
        }
        jugSurface.vertices=liquidPoints;jugSurface.RecalculateNormals();
    }

    void ResetWater(bool full){
        stream.SetActive(false);
        water.SetActive(full);
        if(full)WaterLevel(.116f,Vector3.zero,0,0);
    }

    void WaterLevel(float y,Vector3 hit,float time,float wave){
        float radius=y<.09f ? .072f+(y-.081f)*2.11f : .091f+(y-.09f)*.342f;
        hit.y=0;
        for(int row=0;row<=Rings;row++){
            float r=radius*row/Rings;
            for(int i=0;i<Rim;i++){
                Vector3 p=circle[i]*r;
                float d=(p-hit).magnitude;
                p.y=y+(row==Rings?.0018f:0)+wave*(.0033f*Mathf.Sin(225*d-34*time)/(1+35*d)
                    -.003f*Mathf.Clamp01(1-100*d));
                poolPoints[row*Rim+i]=p;
            }
        }
        pool.vertices=poolPoints;pool.RecalculateNormals();
    }

    void PourWater(Vector3 mouth,Vector3 forward,float u,bool plant){
        if(u<.34f||u>=.8f){
            if(stream.activeSelf){
                stream.SetActive(false);
                if(!plant&&u>=.8f)ResetWater(true);
            }
            return;
        }
        stream.SetActive(true);
        Vector3 view=transform.position-mouth;
        stream.transform.SetPositionAndRotation(mouth,Quaternion.Euler(0,Mathf.Atan2(view.x,view.z)*Mathf.Rad2Deg-56,0));
        Vector3 drift=stream.transform.InverseTransformDirection(forward)*.19f;
        float time=(u-.34f)*4.8f;
        float level=plant?.29f:Mathf.Lerp(.082f,.116f,Mathf.InverseLerp(.375f,.72f,u));
        // Initial downward speed 0.32 m/s. Solve for arrival at the rising surface.
        float fall=(Mathf.Sqrt(.1024f+19.62f*Mathf.Max(0,mouth.y-level))-.32f)/9.81f;
        Vector3 Arc(float t)=>drift*t-Vector3.up*(.32f*t+4.905f*t*t);
        Vector3 impact=Arc(fall);
        Debug.Assert(Mathf.Abs(mouth.y+impact.y-level)<.0001f);
        float age=time-fall;
        if(!plant&&age>=0){
            water.SetActive(true);
            float wave=Mathf.SmoothStep(0,1,age*12)*Mathf.SmoothStep(0,1,(.8f-u)*13);
            WaterLevel(level,stream.transform.TransformPoint(impact)-water.transform.position,age,wave);
        }
        float first=Mathf.Clamp(time-1.68f,0,fall),last=Mathf.Min(time,fall);
        for(int row=0;row<=JetSteps;row++){
            float t=Mathf.Lerp(first,last,(float)row/JetSteps);
            float birth=time-t;
            float flow=Mathf.SmoothStep(0,1,birth*16)*Mathf.SmoothStep(0,1,(1.68f-birth)*6);
            float r=.008f*flow*(1+.08f*Mathf.Sin(birth*67)) / Mathf.Sqrt(1+22*t);
            Vector3 p=Arc(t);
            for(int i=0;i<Sides;i++){
                jetPoints[row*Sides+i]=p+circle[i*Rim/Sides]*r;
            }
        }
        for(int i=0;i<Drops;i++){
            float t=time-1.704f-i*.059f;
            Vector3 p=Arc(Mathf.Clamp(t,0,fall));
            float r=t>=0&&t<fall?.0036f-i*.00065f:0;
            if(i>=3){
                float life=.09f+.014f*(i%4);
                t=Mathf.Repeat(age-.022f*i,.211f);
                p=impact+circle[i*27%Rim]*(.24f*t)+Vector3.up*(4.905f*t*(life-t));
                r=t<life&&age>=t&&age-t<1.68f?.0013f*(plant?.62f:1):0;
            }
            for(int j=0;j<=Latitudes;j++){
                float a=Mathf.PI*j/Latitudes;
                Vector3 center=p+Vector3.up*(1.35f*r*Mathf.Cos(a));
                for(int k=0;k<Sides;k++)
                    jetPoints[(JetSteps+1+i*(Latitudes+1)+j)*Sides+k]=center+circle[k*Rim/Sides]*(r*Mathf.Sin(a));
            }
        }
        jet.vertices=jetPoints;jet.RecalculateNormals();
    }
}
