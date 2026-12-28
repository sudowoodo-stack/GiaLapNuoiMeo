using System;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

public static class HomeCheck
{
    static void Require(bool valid, string field)
    {
        if (!valid) throw new InvalidOperationException("Home • " + field);
    }

    public static void InstallRules()
    {
        var scene=EditorSceneManager.OpenScene("Assets/Home.unity");
        var home=UnityEngine.Object.FindAnyObjectByType<Home>();
        const string path="Assets/HomeRules.asset";
        var rules=AssetDatabase.LoadAssetAtPath<HomeRules>(path);
        if(!rules){
            rules=ScriptableObject.CreateInstance<HomeRules>();
            AssetDatabase.CreateAsset(rules,path);
        }
        home.rules=rules;
        Require(EditorSceneManager.SaveScene(scene),path);
        Run();
    }

    public static void Run()
    {
        var scene = EditorSceneManager.OpenScene("Assets/Home.unity");
        var nodes = scene.GetRootGameObjects().SelectMany(o => o.GetComponentsInChildren<Transform>(true)).ToArray();
        foreach (var node in nodes)
            Require(GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(node.gameObject)==0, node.name);
        int renderers=0;
        foreach(var renderer in nodes.Select(t=>t.GetComponent<Renderer>()).Where(r=>r)){
            var materials=renderer.sharedMaterials;
            Require(materials.Length>0 && materials.All(m=>m&&m.shader&&m.shader.name!="Hidden/InternalErrorShader"),renderer.name+" material");
            if(renderer is SkinnedMeshRenderer skin)Require(skin.sharedMesh,renderer.name+" skin");
            if(renderer is MeshRenderer)Require(renderer.GetComponent<MeshFilter>()?.sharedMesh,renderer.name+" mesh");
            renderers++;
        }
        var home = nodes.Select(t=>t.GetComponent<Home>()).Single(h=>h);
        Require(home.rules && home.rules.wakeSeconds>0 && home.rules.dailyBudget>=0 &&
            home.rules.orangePrice>0 && home.rules.kibblePrice>0 && home.rules.ballPrice>0 && home.rules.matPrice>0,"HomeRules");
        var props = new SerializedObject(home).GetIterator();
        int refs=0;
        while (props.NextVisible(true))
        {
            if (props.propertyType!=SerializedPropertyType.ObjectReference) continue;
            Require(props.objectReferenceValue, props.propertyPath);
            refs++;
        }
        Require(home.GetComponent<Camera>() && home.GetComponent<HDAdditionalCameraData>(), "Camera");
        var profile=home.roomLight.sharedProfile;
        Require(profile && profile.TryGet<DepthOfField>(out _) && profile.TryGet<VisualEnvironment>(out _) &&
            profile.TryGet<HDRISky>(out _) && profile.TryGet<Bloom>(out _), "HDRP");
        foreach(string guid in AssetDatabase.FindAssets("t:Material",new[]{"Assets/Finish"})){
            var mat=AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(guid));
            Require(mat&&mat.shader,guid);
            if(mat.shader.name!="HDRP/Lit")continue;
            Require(mat.GetFloat("_Smoothness") is >=0 and <=1 && mat.GetFloat("_Metallic") is >=0 and <=1,mat.name);
            if(mat.GetTexture("_NormalMap") is Texture2D normal)
                Require(mat.IsKeywordEnabled("_NORMALMAP")&&AssetImporter.GetAtPath(AssetDatabase.GetAssetPath(normal)) is TextureImporter {textureType:TextureImporterType.NormalMap},mat.name+" normal");
            if(mat.GetTexture("_MaskMap") is Texture2D mask)
                Require(!mask.isDataSRGB&&mat.IsKeywordEnabled("_MASKMAP"),mat.name+" mask");
        }
        foreach (var name in new[]{"Window","Paper","Catch","Rim","Desk","Bed","Litter bounce","Bounce","Sill bounce"})
            Require(GameObject.Find(name)?.GetComponent<Light>(),name);
        foreach (var path in new[]{"Dirty","Water","Grain","Meal0","Meal1","Meal2"}) Require(home.care.Find(path),path);
        foreach (var path in new[]{"Jug/Liquid","Scoop/Kibble","Sieve"}) Require(home.tools.Find(path),path);
        foreach (var path in new[]{"DoorL","DoorR","Button1","Button5","Lobby1","Lobby5","Floor1","Floor2","Floor3","Floor4","Floor5"})
            Require(home.lift.Find(path),path);
        foreach (var avatar in new[]{home.anAvatar,home.linhAvatar})
        {
            string s=avatar.Find("Body")?"":".001";
            Require(avatar.Find("Body"+s) && avatar.Find("Head"+s),avatar.name);
            var mesh=avatar.Find("Head"+s).GetComponent<SkinnedMeshRenderer>().sharedMesh;
            Require(Enumerable.Range(0,mesh.blendShapeCount).Any(i=>mesh.GetBlendShapeName(i).EndsWith("Blink")),avatar.name);
            foreach (string side in new[]{"L","R"})
                Require(avatar.Find("Arm"+side+s+"/Forearm"+side+s) &&
                    avatar.Find("Leg"+side+s+"/Shin"+side+s) && avatar.Find("Shoe"+side+s),avatar.name+side);
        }
        Require(home.skies.Length==3 && home.fish.Length==11 && home.koi.Length==12 &&
                home.grains.Length==14 && home.midCoat.Length==11, "arrays");
        foreach (var clip in "Bag Bowl Door Drop Hello Home Keys Kibble Litter Mrrp Oak Purr Rug Sheets Street Stroke Switch Water".Split(' '))
            Require(home.sounds.Any(c=>c.name==clip),clip);
        Require(Home.Direction(Vector3.forward)=="Phía trước"&&Home.Direction(Vector3.back)=="Quay lại"&&
            Home.Direction(Vector3.right)=="Quay sang phải"&&Home.Direction(Vector3.left)=="Quay sang trái","guide");
        Require(Home.AimFloor(new Vector3(0,1,-2),new Vector3(0,-1,2).normalized,out var point)&&
            Mathf.Abs(point.y-.014f)<.001f&&!Home.AimFloor(Vector3.up,Vector3.forward,out _)&&
            !Home.AimFloor(Vector3.up,Vector3.down,out _),"lure bounds");
        foreach(int id in new[]{0,1,2,3,17})
            Require(Home.InWindow(Home.CareCenter(id),id)&&!Home.InWindow(.1f,id)&&!Home.InWindow(.99f,id),"care beat "+id);
        foreach(int fps in new[]{30,144}){
            float fov=64;
            for(int i=0;i<fps/2;i++)fov=Home.EaseView(fov,38,1f/fps);
            Require(Mathf.Abs(fov-(38+26*Mathf.Exp(-5)))<.001f,"camera "+fps);
        }
        Require(Home.Dusk(1080)==0&&Mathf.Approximately(Home.Dusk(1125),.5f)&&Home.Dusk(1170)==1,"dusk");
        var rhythm=new CatNeeds();
        Require(rhythm.Choose(false,420)==CatState.Play&&rhythm.Choose(false,1115)==CatState.Explore&&
            rhythm.Choose(false,1229)==CatState.Explore&&rhythm.Choose(false,1230)==CatState.Sleep,"day cycle");
        rhythm.hunger=81;
        Require(rhythm.Choose(false,1230)==CatState.AskFood,"night meal");
        var needs=new CatNeeds{hunger=99,energy=1};
        Require(needs.Choose(false)==CatState.AskFood && needs.Choose(true)==CatState.Eat,"hunger");
        foreach(Intent intent in Enum.GetValues(typeof(Intent))){
            var test=new DayRhythm();
            int limit=test.Left(intent);
            Require(limit>0&&DayRhythm.Cost(intent)>0,"cost "+intent);
            for(int n=0;n<limit;n++)Require(test.TrySpend(intent),"use "+intent);
            Require(!test.TrySpend(intent)&&test.elapsed==limit*DayRhythm.Cost(intent)&&test.Valid,"cap "+intent);
            Require(test.Overnight(new CatNeeds(),false).Left(intent)==limit,"reset "+intent);
        }
        var bowl=new DayRhythm();
        var mealItems=new Inventory();
        Require(bowl.Offer(mealItems)&&bowl.bowl,"offer meal");
        Require(bowl.Eat(needs)&&Mathf.Approximately(needs.hunger,45),"eat meal");
        Require(!bowl.Eat(needs)&&needs.Choose(false)==CatState.Sleep,"empty bowl");
        Require(needs.Choose(false)==CatState.Sleep,"sleep");
        needs.Tick(50,true,false);needs.mood=3;
        Require(needs.Choose(false)==CatState.Play,"play");
        needs.Care(17);needs.Care(18);
        Require(needs.hygiene==100&&needs.mood>25&&needs.energy<80,"bath and play");
        needs.Tick(99999,false,true);
        Require(needs.Valid && needs.hunger==100 && needs.energy==0,"limits");
        var defaults=ScriptableObject.CreateInstance<HomeRules>();
        var plan=new Inventory();
        var companion=new CatNeeds();
        foreach(var (day,a,b) in new[]{(1,8,11),(2,17,18),(3,0,19)}){
            Require(!plan.Complete(day,b,companion)&&!plan.Complete(day,b,companion)&&plan.Complete(day,a,companion)
                &&!plan.Complete(day,a,companion)&&plan.stamps==day&&companion.bond==day*2,"daily activity");
            plan.Complete(day+1,5,companion);
            Require(plan.errands==0,"reset plan");
        }
        try{
            var items=new Inventory();
            Require(items.Buy(defaults,22)&&items.Buy(defaults,23)&&defaults.dailyBudget-items.spent==3000,"shop");
            Require(!items.Buy(defaults,26),"overspend");
            items.Reward(needs,1);items.Reward(needs,5);
            Require(items.salmon==3 && items.Buy(defaults,27) && items.Buy(defaults,26) && !items.Buy(defaults,26),"inventory");
            defaults.dailyBudget=0;
            Require(!new Inventory().Buy(defaults,22),"empty wallet");
        }finally{UnityEngine.Object.DestroyImmediate(defaults);}
        needs.bond=100;Require(needs.Level==5,"bond");
        var music=Resources.Load<AudioClip>("Evening");
        Require(Resources.Load<Texture2D>("MucPortrait"),"bag portrait");
        Require(music && music.length>=35 && music.channels==2,"Evening");
        SaveCheck.Run(home.rules);
        Debug.Log($"HOME VERIFIED nodes={nodes.Length} refs={refs} renderers={renderers}");
    }
}
