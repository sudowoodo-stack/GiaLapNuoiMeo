using UnityEngine;

public partial class Home
{
    readonly Transform[,] careEffects=new Transform[3,3];
    int effectRow=-1;

    Transform MakeCareEffect(int row){
        var root=new GameObject(row==0?"Heart":row==1?"Bubble":"Spark").transform;
        root.SetParent(cat,false);
        // CareProp uses Unity's shared primitive meshes. The cat owns the entire pool.
        void Part(PrimitiveType shape,Vector3 size,Vector3 center,Color color,float roll=0){
            var part=CareProp(root.name,shape,size,color);
            part.SetParent(root,false);
            part.SetLocalPositionAndRotation(center,Quaternion.Euler(0,0,roll));
            part.GetComponent<Renderer>().shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            part.gameObject.SetActive(true);
        }
        if(row==0){
            Color rose=new(1,.075f,.21f);
            Part(PrimitiveType.Cube,new(.6f,.6f,.17f),new(0,-.07f,0),rose,45);
            for(int side=-1;side<=1;side+=2)
                Part(PrimitiveType.Sphere,new(.6f,.6f,.25f),new(side*.21f,.14f,0),rose);
        }else if(row==1){
            Part(PrimitiveType.Sphere,Vector3.one,Vector3.zero,new(.47f,.86f,1));
            Part(PrimitiveType.Sphere,new(.23f,.16f,.08f),new(-.16f,.21f,-.425f),Color.white,35);
        }else{
            Color gold=new(1,.76f,.08f);
            Part(PrimitiveType.Sphere,new(.2f,1,.16f),Vector3.zero,gold);
            Part(PrimitiveType.Sphere,new(.83f,.2f,.16f),Vector3.zero,gold);
        }
        Debug.Assert(root.childCount==(row==0?3:2));
        return root;
    }

    void TickCareEffects(){
        int row=active switch{
            0 when AwakeCat&&pet>0=>0,
            11 when hand.gameObject.activeSelf||observing=>0,
            17 when careTowel&&careTowel.gameObject.activeSelf=>1,
            18 when careBall&&careBall.gameObject.activeSelf=>2,
            _=>-1};
        if(effectRow!=row){
            if(effectRow>=0)for(int i=0;i<3;i++){
                var old=careEffects[effectRow,i];
                if(old)old.gameObject.SetActive(false);
            }
            effectRow=row;
        }
        if(row<0||Time.timeScale==0)return;
        // Anchor to the physical prop, but face the real viewer even in co-op.
        Vector3 center=row==2?careBall.position:row==1?careTowel.position:
            active==11?cat.position+cat.forward*.23f+Vector3.up*.16f:head.position;
        var view=eye.transform;
        float spacing=active==11?.08f:row==2?.094f:.13f;
        float lifetime=active==11?.18f:row==2?.16f:.22f;
        for(int i=0;i<3;i++){
            float u=(handPhase-(active==11?.43f:.31f)-i*spacing)/lifetime;
            var fx=careEffects[row,i];
            if(u<=0||u>=1){
                if(fx&&fx.gameObject.activeSelf)fx.gameObject.SetActive(false);
                continue;
            }
            if(!fx)fx=careEffects[row,i]=MakeCareEffect(row);
            if(!fx.gameObject.activeSelf)fx.gameObject.SetActive(true);
            float side=i==1?1:-1;
            float spread=(active==0?.135f:row==1?.084f:.059f)+u*.034f;
            var p=center+view.right*(side*spread)+Vector3.up*(.036f+u*.104f);
            fx.SetPositionAndRotation(p,view.rotation*Quaternion.Euler(0,0,side*(row==2?90*u:14)));
            float size=(row==1?.022f:.036f)*Mathf.Sin(Mathf.PI*u);
            fx.localScale=Vector3.one*(size/cat.lossyScale.x);
        }
    }
}
