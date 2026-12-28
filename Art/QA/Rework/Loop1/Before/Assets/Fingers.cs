using UnityEngine;

public partial class Home
{
    SkinnedMeshRenderer openFingers, gripFingers, jugFingers;

    void InitFingers(){
        openFingers=hand.GetComponentInChildren<SkinnedMeshRenderer>(true);
        gripFingers=grip.GetComponentInChildren<SkinnedMeshRenderer>(true);
        jugFingers=jug.GetComponentInChildren<SkinnedMeshRenderer>(true);
        foreach(var skin in new[]{openFingers,gripFingers,jugFingers})
            Debug.Assert(skin && skin.sharedMesh.blendShapeCount==5 && skin.sharedMesh.GetBlendShapeName(0).EndsWith("Index"));
    }

    void TickFingers(){
        var skin=hand.gameObject.activeInHierarchy?openFingers:
            grip.gameObject.activeInHierarchy?gripFingers:
            jug.gameObject.activeInHierarchy?jugFingers:null;
        if(!skin)return;
        float u=handPhase;
        for(int k=0;k<5;k++){
            float delay=(k==4?1:k)*.009f;
            float weight;
            if(skin!=openFingers){
                // Closed basis matches the handle. Keep contact while carrying.
                float edge=Mathf.Min(u,1-u);
                if(tools.gameObject.activeSelf){
                    float start=active==3?.084f:.12f;
                    weight=.29f*(1-Ease(edge,start+delay,start+.071f+delay));
                }else{
                    float close=Ease(u,.18f+delay,.262f+delay);
                    float release=active is 22 or 23 or 25?0:Ease(u,.713f+delay,.815f+delay);
                    weight=.94f*(1-close*(1-release));
                }
            }else if(active is 6 or 12 or 13 or 14 or 20 or 21){
                float reach=Ease(u,.13f+delay,.36f+delay)*(1-Ease(u,.67f,.87f));
                float press=Ease(u,.37f,.47f)*(1-Ease(u,.5f,.61f));
                weight=k==0?.17f*(1-press):reach*(k==4?.55f:.66f+.08f*k);
            }else if(active==0){
                float wave=Mathf.Sin((u-.27f-delay)*8*Mathf.PI);
                weight=pet*(.09f+.035f*k+.06f*wave);
            }else if(active is 17 or 18){
                float reach=Ease(u,.16f+delay,.31f+delay)*(1-Ease(u,.72f,.84f));
                float release=active==18?Ease(u,.29f,.39f)*(1-Ease(u,.61f,.72f)):0;
                weight=reach*(1-.91f*release)*(active==17?.16f+.045f*k:.50f+.058f*k);
            }else if(active==11){
                weight=.13f*(1-Ease(u,.26f,.45f)*(1-Ease(u,.64f,.78f)));
            }else if(active is 8 or 24){
                weight=.41f+.25f*Mathf.Sin((u-delay)*(active==8?25:35));
            }else{
                weight=.58f*Ease(u,.22f+delay,.38f+delay)*(1-Ease(u,.64f,.78f));
            }
            skin.SetBlendShapeWeight(k,100*weight);
        }
    }
}
