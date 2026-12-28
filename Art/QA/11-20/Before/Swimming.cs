using UnityEngine;

public partial class Home
{
    struct Swimmer
    {
        public SkinnedMeshRenderer skin;
        public int bendL,bendR,tailL,tailR,fin;
        public Quaternion rest,heading;
        public Vector3 position;
        public float beat;
    }
    Swimmer[] tankSchool,pondSchool;

    void InitSwimming(){
        tankSchool=PrepareSchool(fish);
        pondSchool=PrepareSchool(koi);
    }

    static Swimmer[] PrepareSchool(Transform[] group){
        var school=new Swimmer[group.Length];
        for(int i=0;i<group.Length;i++){
            var skin=group[i].GetComponentInChildren<SkinnedMeshRenderer>(true);
            ref var s=ref school[i];
            s.rest=group[i].rotation;
            s.heading=Quaternion.identity;
            s.position=group[i].position;
            s.beat=i*2.4f;
            s.skin=skin;
            if(!skin)continue;
            s.bendL=Shape(skin,"BendL");s.bendR=Shape(skin,"BendR");
            s.tailL=Shape(skin,"TailL");s.tailR=Shape(skin,"TailR");
            s.fin=Shape(skin,"Fin");
        }
        return school;
    }

    void Swim(bool pond){
        var school=pond?pondSchool:tankSchool;
        var group=pond?koi:fish;
        float dt=Time.deltaTime;
        if(dt<=0)return;
        float t=Time.time,food=pond?gathering:feeding;
        float spacing=pond?.37f:.058f;
        Vector3 center=pond?streetOrigin+new Vector3(8,0,1):new Vector3(-2.15f,0,-.02f);
        for(int i=0;i<school.Length;i++){
            ref var s=ref school[i];
            float lane=(i%3)*.5f;
            float phase=i*2.4f+t*(pond?.54f-.23f*lane:.68f+.013f*i);
            phase+=.21f*Mathf.Sin(t*.86f+i);
            float x=Mathf.Cos(phase),z=Mathf.Sin(phase);
            float rise=Mathf.Sin(phase*2.6f+i);
            Vector3 goal=pond
                ?new Vector3(x*(.52f+.67f*lane),.21f+.03f*rise,z*(.92f+1.28f*lane))
                :new Vector3(x*(.033f+.021f*lane),1.042f+.033f*rise+.04f*(lane-.5f),z*(.21f+.046f*lane));
            Vector3 meal=pond
                ?new Vector3(-.87f+x*(.19f+.19f*lane),.266f+.011f*rise,z*(.38f+.43f*lane))
                :new Vector3(.012f+x*.044f,1.144f+.012f*rise,.02f+z*(.075f+.059f*lane));
            goal=Vector3.Lerp(goal,meal,food);
            for(int j=0;j<school.Length;j++){
                if(i==j)continue;
                Vector3 gap=s.position-school[j].position;
                if(gap.sqrMagnitude<spacing*spacing)
                    goal+=gap.normalized*(spacing-gap.magnitude)*1.5f;
            }
            if(pond){
                // Inner ellipse leaves room for a fully extended tail.
                Vector2 uv=Vector2.ClampMagnitude(new Vector2(goal.x/1.3f,goal.z/2.48f),1);
                goal=new Vector3(uv.x*1.3f,Mathf.Clamp(goal.y,.15f,.278f),uv.y*2.48f);
            }else{
                goal=new Vector3(Mathf.Clamp(goal.x,-.07f,.06f),Mathf.Clamp(goal.y,.98f,1.156f),Mathf.Clamp(goal.z,-.27f,.27f));
            }
            Debug.Assert(pond ? (goal.x/1.3f)*(goal.x/1.3f)+(goal.z/2.48f)*(goal.z/2.48f)<=1.00001f && goal.y<.28f
                              : Mathf.Abs(goal.x)<=.071f && Mathf.Abs(goal.z)<=.271f && goal.y<1.16f);
            float cruise=pond?.65f:.16f;
            Vector3 step=Vector3.ClampMagnitude((goal+center-s.position)*(1-Mathf.Exp(-dt*(pond?3:6))),cruise*1.75f*dt);
            s.position+=step;
            float speed=Mathf.Clamp01(step.magnitude/(dt*cruise));
            Vector3 forward=step;
            float pitchLimit=.32f*new Vector2(step.x,step.z).magnitude;
            forward.y=Mathf.Clamp(step.y,-pitchLimit,pitchLimit);
            if(forward.sqrMagnitude>1e-12f)
                s.heading=Quaternion.RotateTowards(s.heading,Quaternion.LookRotation(forward),(pond?160:310)*dt);
            s.beat+=dt*(pond?5:9)*(1+speed);
            float wave=Mathf.Sin(s.beat);
            group[i].SetPositionAndRotation(s.position,s.heading*Quaternion.Euler(0,2*wave,0)*s.rest);
            if(!s.skin)continue;
            float bend=wave*(42+40*speed),tail=Mathf.Sin(s.beat-1.05f)*(58+40*speed);
            s.skin.SetBlendShapeWeight(s.bendL,Mathf.Max(0,-bend));
            s.skin.SetBlendShapeWeight(s.bendR,Mathf.Max(0,bend));
            s.skin.SetBlendShapeWeight(s.tailL,Mathf.Max(0,-tail));
            s.skin.SetBlendShapeWeight(s.tailR,Mathf.Max(0,tail));
            s.skin.SetBlendShapeWeight(s.fin,50+45*Mathf.Sin(s.beat*.63f));
        }
    }
}

