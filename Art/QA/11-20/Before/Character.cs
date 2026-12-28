using UnityEngine;

public partial class Home
{
    public Texture2D linhJournal;
    const string CharacterKey="muc.character";
    bool female;
    string PlayerName=>female?"Linh":"An";

    void InitCharacter(){
        // Animate the original wrist frame. Only its mesh changes proportions.
        Transform Wrist(Transform mesh){
            var wrist=new GameObject(mesh.name+" wrist").transform;
            wrist.SetPositionAndRotation(mesh.position,mesh.rotation);
            wrist.gameObject.SetActive(mesh.gameObject.activeSelf);
            mesh.SetParent(wrist,false);
            mesh.SetLocalPositionAndRotation(Vector3.zero,Quaternion.identity);
            mesh.gameObject.SetActive(true);
            return wrist;
        }
        hand=Wrist(hand);grip=Wrist(grip);jug=Wrist(jug);typing=Wrist(typing);left=Wrist(left);
        ChooseCharacter(!checking&&PlayerPrefs.GetInt(CharacterKey)==1);
    }

    void ChooseCharacter(bool isFemale){
        if(female==isFemale)return;
        female=isFemale;
        var block=new MaterialPropertyBlock();
        foreach(var wrist in new[]{hand,grip,jug,typing,left}){
            // FBX local Y runs along the fingers. Keep the pinch point fixed in wrist space.
            var anchor=Quaternion.Inverse(restHand)*(wrist==grip||wrist==jug
                ?new Vector3(-.05f,-.025f,.076f):new Vector3(0,-.032f,.17f));
            wrist.localScale=female?new Vector3(.89f,1,.92f):Vector3.one;
            var mesh=wrist.GetChild(0);
            mesh.localPosition=new Vector3(anchor.x/wrist.localScale.x-anchor.x,0,anchor.z/wrist.localScale.z-anchor.z);
            Debug.Assert((Vector3.Scale(mesh.localPosition+anchor,wrist.localScale)-anchor).sqrMagnitude<1e-10f);
            var renderer=mesh.GetComponentInChildren<Renderer>(true);
            var materials=renderer.sharedMaterials;
            for(int i=0;i<materials.Length;i++){
                // Linear multipliers preserve the original woven fabric and nail texture.
                Vector4 tint=materials[i].name switch{
                    "Hand_Chambray"=>new(4.6f,.58f,.21f,1),
                    "Hand_Cuff"=>new(1.75f,.23f,.11f,1),
                    "Hand_Nail"=>new(.65f,.17f,.23f,1),
                    _=>Vector4.zero};
                if(tint==Vector4.zero)continue;
                block.SetVector("_BaseColor",tint);
                renderer.SetPropertyBlock(female?block:null,i);
            }
        }
        if(!checking){PlayerPrefs.SetInt(CharacterKey,female?1:0);PlayerPrefs.Save();}
    }

    void DrawJournal(float w){
        var page=female?linhJournal:journal;
        float width=Mathf.Min(1190,w-48),height=width*(female?930f/1552:page.height/(float)page.width);
        GUI.DrawTexture(new Rect((w-width)/2,(900-height)/2,width,height),page);
    }
}
