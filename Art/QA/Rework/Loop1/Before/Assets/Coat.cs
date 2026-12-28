using UnityEngine;
using System.Linq;

public partial class Home
{
    public Mesh[] midCoat;
    Mesh[] closeCoat;
    Renderer[] coat;
    SkinnedMeshRenderer[] midSkin;
    bool distant;
    void InitCoat(){
        coat=new[]{cat,walker,nap}.SelectMany(t=>t.GetComponentsInChildren<Renderer>(true)).ToArray();
        closeCoat=coat.Select(r=>r is SkinnedMeshRenderer sk?sk.sharedMesh:r.GetComponent<MeshFilter>().sharedMesh).ToArray();
        Debug.Assert(coat.Length==midCoat.Length);
        // Each skinned LOD needs its own vertex buffer, even when the blend shapes match.
        midSkin=new SkinnedMeshRenderer[coat.Length];
        for(int i=0;i<coat.Length;i++){
            if(coat[i] is not SkinnedMeshRenderer source)continue;
            var part=new GameObject(source.name+"Mid"){layer=source.gameObject.layer};
            part.transform.SetParent(source.transform,false);
            var mid=midSkin[i]=part.AddComponent<SkinnedMeshRenderer>();
            mid.enabled=false;
            mid.sharedMesh=midCoat[i];
            mid.sharedMaterials=source.sharedMaterials;
            mid.bones=source.bones;
            mid.rootBone=source.rootBone;
            mid.localBounds=source.localBounds;
            mid.shadowCastingMode=source.shadowCastingMode;
        }
    }
    void CoatDistance(){
        if(outside||riding||Time.timeScale==0)return;
        float distance=Vector3.Distance(transform.position,targets[0])*eye.fieldOfView/64;
        bool changed=distant?distance<=1.55f:distance>=1.9f;
        if(changed)distant=!distant;
        if(!changed&&!distant)return;
        for(int i=0;i<coat.Length;i++){
            if(coat[i] is SkinnedMeshRenderer sk){
                var mid=midSkin[i];
                if(changed){sk.enabled=!distant;mid.enabled=distant;}
                if(distant&&mid.gameObject.activeInHierarchy)
                    for(int j=0;j<midCoat[i].blendShapeCount;j++){
                        float weight=sk.GetBlendShapeWeight(j);
                        if(!Mathf.Approximately(weight,mid.GetBlendShapeWeight(j)))mid.SetBlendShapeWeight(j,weight);
                    }
            }
            else if(changed)coat[i].GetComponent<MeshFilter>().sharedMesh=(distant?midCoat:closeCoat)[i];
        }
    }
}
