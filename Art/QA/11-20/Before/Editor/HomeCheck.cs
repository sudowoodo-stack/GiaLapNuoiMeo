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
        var home=UnityEngine.Object.FindFirstObjectByType<Home>();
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
            profile.TryGet<HDRISky>(out _), "HDRP");
        foreach (var name in new[]{"Window","Paper","Catch","Rim","Desk","Bed","Litter bounce"})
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
        var needs=new CatNeeds{hunger=99,energy=1};
        Require(needs.Choose(false)==CatState.AskFood && needs.Choose(true)==CatState.Eat,"hunger");
        Require(needs.CanFeed(true,false)&&!needs.CanFeed(true,true),"emergency meal");
        needs.Care(1);
        Require(!needs.CanFeed(true,false)&&needs.CanFeed(false,false),"normal meal");
        Require(needs.Choose(false)==CatState.Sleep,"sleep");
        needs.Tick(50,true,false);needs.mood=3;
        Require(needs.Choose(false)==CatState.Play,"play");
        needs.Care(17);needs.Care(18);
        Require(needs.hygiene==100&&needs.mood>25&&needs.energy<80,"bath and play");
        needs.Tick(99999,false,true);
        Require(needs.Valid && needs.hunger==100 && needs.energy==0,"limits");
        var defaults=ScriptableObject.CreateInstance<HomeRules>();
        try{
            var items=new Inventory();
            Require(items.Buy(defaults,22)&&items.Buy(defaults,23)&&defaults.dailyBudget-items.spent==3000,"shop");
            Require(!items.Buy(defaults,26),"overspend");
            items.Reward(needs,1);items.Reward(needs,5);
            Require(items.salmon==2 && items.Buy(defaults,27) && items.Buy(defaults,26) && !items.Buy(defaults,26),"inventory");
            defaults.dailyBudget=0;
            Require(!new Inventory().Buy(defaults,22),"empty wallet");
        }finally{UnityEngine.Object.DestroyImmediate(defaults);}
        needs.bond=100;Require(needs.Level==5,"bond");
        var music=Resources.Load<AudioClip>("Evening");
        Require(music && music.length>=35 && music.channels==2,"Evening");
        SaveCheck.Run(home.rules);
        Debug.Log($"HOME VERIFIED nodes={nodes.Length} refs={refs} renderers={renderers}");
    }
}
